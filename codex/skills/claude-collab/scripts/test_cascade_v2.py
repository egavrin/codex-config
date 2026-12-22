#!/usr/bin/env python3
"""Black-box tests for Cascade v2. Use a disposable home and the legacy fake CLI.

Failures to prevent: skipped project checks, fabricated passes, an expanded write scope,
lost repairs, stale evidence, repeated reviews, wrong routing, and raw check output.
"""
import hashlib
import json
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_cascade as legacy


def patch(old, new, path='a.txt'):
    return f'--- a/{path}\n+++ b/{path}\n@@ -1 +1 @@\n-{old}\n+{new}\n'


class Workflow(unittest.TestCase):
    def setUp(self):
        f = self.f = legacy.Cascade()
        f.setUp()
        self.addCleanup(f.doCleanups)
        for file in Path(__file__).parent.glob('*.py'):
            if not file.name.startswith('test_') and not f.script.with_name(file.name).exists():
                shutil.copyfile(file, f.script.with_name(file.name))
        # Capture synthetic packets only. Preserve the fake's existing permission checks.
        f.cli.write_text(f.cli.read_text().replace(
            'packet=json.load(sys.stdin)',
            "packet=json.load(sys.stdin)\n"
            "if scenario!='memory':(home/(role+'.json')).write_text(json.dumps(packet))"
        ).replace(
            "if scenario=='text-code':",
            "if scenario=='bad-recheck' and role=='fable':\n"
            "    verdict='FIXED'; diff=" + repr(patch('draft', 'wrong', 'b.txt')) + "\n"
            "if scenario=='text-code':"
        ))
        self.integrated = ('--project-check', 'integrated')
        f.manifest['integrated'] = [[sys.executable, '-IB', '-c',
            "from pathlib import Path; import sys; sys.exit(Path('a.txt').read_text()=='old\\n')"]]
        self.host = ('--project-check', 'build', '--project-check', 'journey')

    def run_v2(self, *args, ok=True, route='complex', mode='patch'):
        return self.f.run_case(route, mode, options=('--v2', *args), ok=ok)

    def ack(self, **replace):
        doc = {k: self.f.status[k] for k in ('contract_sha256', 'candidate_sha256')}
        doc['checks'] = [{'name': name, 'exit': 0, 'evidence_sha256': hashlib.sha256(name.encode()).hexdigest()}
                         for name in ('build', 'journey')]
        doc.update(replace)
        path = self.f.home / 'evidence.json'
        path.write_text(json.dumps(doc))
        path.chmod(0o600)
        return path

    def change(self, old, new):
        file = self.f.home / 'change.diff'
        file.write_text(patch(old, new))
        return file

    def test_exclusive_project_checks_and_receipt_fields(self):
        f = self.f
        self.run_v2(*self.integrated, *self.host, '--preflight', ok=False)
        self.run_v2('--project-check', 'build', '--project-check', 'build', '--preflight', ok=False)
        self.assertEqual(f.calls(), [])

    def test_duplicate_keys_cannot_mask_failed_checks(self):
        f = self.f
        self.run_v2(*self.host, ok=False)
        origin = f.out
        receipt = self.ack()
        receipt.write_text(receipt.read_text().replace('"exit": 0', '"exit": 1, "exit": 0', 1))
        self.run_v2(*self.host, '--resume', origin, '--project-result', receipt, ok=False)
        self.assertEqual(f.models(), ['sonnet', 'opus'])

    def test_receipt_must_match_prior_candidate_even_on_repair(self):
        f = self.f
        (f.project / 'check.py').write_text('from pathlib import Path\nassert Path("a.txt").is_file()\n')
        self.assertEqual(self.run_v2(*self.host, ok=False)['status'], 'PENDING_PROJECT_CHECKS')
        predicted = hashlib.sha256(json.dumps({'a.txt': 'manual\n'}).encode()).hexdigest()
        self.run_v2(*self.host, '--resume', f.out, '--repair', self.change('draft', 'manual'),
                    '--project-result', self.ack(candidate_sha256=predicted), ok=False)
        self.assertEqual(f.models(), ['sonnet', 'opus'])

    def test_external_wait_then_matched_evidence(self):
        f = self.f
        before = self.run_v2(*self.host, ok=False)
        self.assertEqual(before['status'], 'PENDING_PROJECT_CHECKS')
        self.assertTrue(before['resumable'])
        self.assertNotIn('fable_sha256', before)
        self.assertEqual(f.models(), ['sonnet', 'opus'])
        result = self.run_v2(*self.host, '--resume', f.out, '--project-result', self.ack())
        self.assertEqual(result['status'], 'READY_FOR_ASTRA')
        self.assertEqual(result['candidate_sha256'], result['fable_sha256'])
        self.assertEqual(result['traffic']['live_requests'], 1)
        self.assertEqual(f.models(), ['sonnet', 'opus', 'fable'])
        self.assertNotIn('evidence_sha256', (f.home / 'fable.json').read_text())
        self.assertEqual((f.project / 'a.txt').read_text(), 'old\n')

    def test_malformed_stale_failed_or_replaced_checks_do_not_dispatch(self):
        f = self.f
        self.run_v2(*self.host, ok=False)
        state, source = f.status, f.out
        receipt = self.ack()
        valid = json.loads(receipt.read_text())
        row = valid['checks'][0]
        for bad in (
            {'candidate_sha256': '0'*64}, {'contract_sha256': 'a'*64}, {'checks': []},
            {'checks': [row, row]}, {'checks': [row]},
            {'checks': [dict(row, exit=1), valid['checks'][1]]},
            {'checks': [dict(row, exit=False), valid['checks'][1]]},
            {'checks': [dict(row, evidence_sha256='bad'), valid['checks'][1]]},
            {'checks': [dict(row, log='LOCAL_ONLY_FIXTURE'), valid['checks'][1]]},
        ):
            receipt.write_text(json.dumps(dict(valid, **bad)))
            self.run_v2(*self.host, '--resume', source, '--project-result', receipt, ok=False)
        self.run_v2(*self.integrated, '--resume', source, ok=False)
        f.run_case('complex', options=('--resume', source), ok=False)
        self.assertTrue(state['resumable'])
        self.assertEqual(f.models(), ['sonnet', 'opus'])

    def test_group_before_fable_and_resume_after_interruption(self):
        f = self.f
        f.manifest['integrated'][0][-1] = ("from pathlib import Path; import sys; "
            "sys.exit(int(Path('a.txt').read_text().strip()!='manual'))")
        f.manifest['focused'][0][0][-1] = 'manual'
        blocked = self.run_v2(*self.integrated, ok=False)
        self.assertEqual(blocked['status'], 'CHECKS_FAILED')
        self.assertTrue(blocked['resumable'])
        self.assertEqual(f.models(), ['sonnet', 'opus'])
        f.case('quota')
        wait = self.run_v2(*self.integrated, '--resume', f.out, '--repair', self.change('draft','manual'), ok=False)
        self.assertEqual(wait['status'], 'PENDING_FABLE')
        self.assertIn('+manual', (f.out / 'candidate.diff').read_text())
        f.case('normal')
        result = self.run_v2(*self.integrated, '--resume', f.out)
        self.assertEqual(f.models(), ['sonnet', 'opus', 'fable'])
        self.assertEqual(result['candidate_sha256'], result['fable_sha256'])
        self.assertIn('+manual', (f.out / 'candidate.diff').read_text())
        self.assertIn('change_from_base', (f.home / 'fable.json').read_text())
        self.assertEqual((f.project / 'a.txt').read_text(), 'old\n')

    def test_failed_fable_correction_cannot_pass(self):
        self.f.case('fable-fix')
        result = self.run_v2(*self.integrated, ok=False)
        self.assertEqual(result['status'], 'CHECKS_FAILED')
        self.assertEqual(self.f.models(), ['sonnet', 'opus', 'fable'])

    def test_default_and_promotion_require_project_checks(self):
        f = self.f
        f.manifest['integrated'] = []
        self.run_v2(*self.integrated, ok=False)
        self.assertEqual(f.models(), [])
        f.case('promote-opus')
        wait = self.run_v2(route='standard',ok=False)
        self.assertEqual(wait['status'], 'PENDING_PROJECT_CHECKS')
        self.assertEqual(wait['route'], 'complex')
        self.assertEqual(f.models(), ['sonnet','opus'])

    def test_sanitized_feedback_and_single_dispatch(self):
        f = self.f
        (f.project / 'check.py').write_text(
            "from pathlib import Path\nprint('LOCAL_ONLY_FIXTURE')\n"
            "if Path('a.txt').read_text().strip()!='draft': raise SystemExit(0)\n"
            "print('CASCADE_FEEDBACK ' + '{\"name\":\"selection\",\"expected\":\"final\",\"observed\":\"draft\"}')\n"
            "raise SystemExit(1)\n"
        )
        self.run_v2(*self.integrated, ok=False)
        self.assertEqual(f.models(), ['sonnet','opus'])
        review = json.loads((f.home / 'opus.json').read_text())
        evidence = json.loads(review['diffs'][-1])['checks'][0]
        self.assertEqual(evidence['name'], 'selection')
        self.assertEqual(evidence['expected'], 'final')
        self.assertEqual(evidence['observed'], 'draft')
        self.assertNotIn('LOCAL_ONLY_FIXTURE', str(review))

    def test_focused_recheck_is_bound_to_delta_and_contracts(self):
        f = self.f
        f.add_package('b.txt')
        f.manifest['focused'][0][0] = [sys.executable, '-IB', '-c',
            "from pathlib import Path; assert Path('a.txt').read_text().strip() in ('draft','manual')"]
        for name in ('contract.txt', 'irrelevant.txt'):
            (f.project / name).write_text('input for ' + name)
        file = f.packets[0]
        pkt = json.loads(file.read_text())
        pkt['sources'] = ['contract.txt','irrelevant.txt']
        file.write_text(json.dumps(pkt))
        self.run_v2(*self.integrated)
        origin = f.out
        original = json.loads((f.home / 'fable.json').read_text())
        self.assertIn('b.txt',original['sources'])
        diff = self.change('draft','manual')
        args = (*self.integrated,'--resume',origin,'--recheck',diff,'--context','contract.txt')
        self.run_v2(*args,'--context','check.py',ok=False)
        self.assertEqual(f.models().count('fable'),1)
        f.case('bad-recheck')
        self.run_v2(*args,ok=False)
        f.case('normal')
        result = self.run_v2(*args)
        review = json.loads((f.home / 'fable.json').read_text())
        self.assertEqual(set(review['sources']),{'a.txt','contract.txt'})
        self.assertEqual(review['scope'],['a.txt'])
        self.assertEqual(review['sources']['a.txt'],'manual\n')
        self.assertIn('communication_policy',review)
        self.assertEqual(json.loads(review['diffs'][-1])['recheck_delta'],diff.read_text())
        self.assertNotIn('change_from_base',review['diffs'][-1])
        self.assertEqual(result['traffic']['live_requests'],1)
        self.assertEqual(result['fable_sha256'],result['candidate_sha256'])
        self.assertIn('+draft',(f.out / 'candidate.diff').read_text())
        self.assertEqual(f.models().count('sonnet'),2)
        self.assertEqual(f.models().count('opus'),2)

    def test_repair_needs_fresh_host_evidence(self):
        f = self.f
        (f.project / 'check.py').write_text('from pathlib import Path\nassert Path("a.txt").is_file()\n')
        self.run_v2(*self.host,ok=False)
        old = self.ack()
        origin = f.out
        delta = self.change('draft','manual')
        self.run_v2(*self.host,'--resume',origin,'--repair',delta,'--project-result',old,ok=False)
        self.assertNotIn('fable',f.models())
        self.assertEqual(self.run_v2(*self.host,'--resume',origin,'--repair',delta,ok=False)['status'],
                         'PENDING_PROJECT_CHECKS')
        self.run_v2(*self.host,'--resume',f.out,'--project-result',self.ack())
        self.assertEqual(f.models(),['sonnet','opus','fable'])
        self.assertIn('+manual',(f.out/'candidate.diff').read_text())
        self.run_v2(*self.host,'--resume',f.out,'--repair',delta,ok=False)

    def test_legacy_and_text_paths(self):
        f = self.f
        f.run_case('complex')
        self.run_v2(*self.integrated,'--resume',f.out,ok=False)
        self.assertEqual(f.models(),['sonnet','opus','fable'])
        self.assertEqual(self.run_v2(route='standard')['status'],'READY_FOR_ASTRA')
        self.assertEqual(self.run_v2(mode='design')['status'],'READY_FOR_ASTRA')
        self.assertEqual(self.run_v2(mode='review')['status'],'READY_FOR_ASTRA')
        f.case('memory')
        count = len(f.calls())
        result = self.run_v2('--read-only',mode='design')
        self.assertNotIn('artifact',result)
        self.assertEqual(count,len(f.calls()))


if __name__ == '__main__':
    unittest.main(verbosity=2)
