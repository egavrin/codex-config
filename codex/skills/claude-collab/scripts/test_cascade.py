#!/usr/bin/env python3
"""Black-box cascade workflows. No access to a real login or a real model.

Failure cases: unsupported or misidentified model, missing quota, paid usage,
ambient credentials or tools, hanging child, interrupted checkpoint, sibling
drift, false acceptance, untrusted checks, plan writes, malformed patches,
scope overlap, contract changes, packet overflow and stale evidence.
"""

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name('bridge.py')
FAKE = r"""
import json, os, sys, time
from pathlib import Path
home = Path(__file__).parent
args = sys.argv[1:]
scenario = (home/'scenario').read_text()
def emit(x): print(json.dumps(x), flush=True)
def record(value):
    if scenario != 'memory':
        with (home/'calls').open('a') as f: f.write(value+'\n')
def value(option): return args[args.index(option)+1]
assert not any(k.startswith(('ANTHROPIC_', 'CLAUDE_CODE_OAUTH','OPENAI_', 'AWS_')) for k in os.environ)
assert 'LOCAL_ONLY_FIXTURE' not in str(args)
if '--version' in args:
    print('2.1.353' if scenario=='old' else '2.1.354');sys.exit()
if '--help' in args:
    print('--safe-mode --restricted --tools --no-session-persistence --setting-sources --strict-mcp-config --settings --max-turns --permission-mode --permission-prompts --disable-slash-commands --model --effort --output-format --verbose --include-partial-messages');sys.exit()
assert '--safe-mode' in args and '--restricted' in args and '--strict-mcp-config' in args
if 'auth' in args:
    record('auth')
    emit(dict(loggedIn=True,authMethod='api_key' if scenario=='key' else 'claude.ai',apiProvider='firstParty',subscriptionType='max'));sys.exit()
assert value('--tools')=='' and value('--max-turns')=='1' and '--no-session-persistence' in args
if '/usage' in args:
    record('usage')
    rows=[dict(kind='weekly_all',percent=100 if scenario=='full' else 10)]
    if scenario!='unknown':
        rows.append(dict(kind='weekly_scoped',scope=dict(model=dict(display_name='Fable')),percent=100 if scenario=='quota' else 7))
    if scenario=='badmeter': rows[0]['percent']=False
    if scenario=='session-full': rows.append(dict(kind='session',percent=100))
    emit(dict(usage_report=dict(rate_limits=dict(limits=rows,extra_usage=dict(is_enabled=scenario=='paid')))));sys.exit()
assert value('--effort')=='high'
assert os.environ.get('CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK')=='1'
model=value('--model')
role={'claude-opus-5-6':'opus','claude-sonnet-5-6':'sonnet','claude-fable-5-2':'fable'}[model]
packet=json.load(sys.stdin)
assert 'communication_policy' in packet and 'LOCAL_ONLY_FIXTURE' not in json.dumps(packet)
text=packet['mode']=='review'
if not text:assert value('--permission-mode')=='dontAsk' and value('--permission-prompts')=='none'
record(role)
if scenario=='memory':
    try:(home/'leak').write_text('unexpected')
    except OSError:pass
    else:sys.exit(1)
if scenario=='hang': time.sleep(20)
if scenario=='wrong' and role=='fable':model='claude-opus-5-6'
if scenario=='older' and role=='sonnet':model='claude-sonnet-5-5'
if scenario=='bad-json':print('{');sys.exit()
emit(dict(type='system',subtype='init',model=model,tools=['Edit'] if scenario=='tools' else [],plugins=[],mcp_servers=[]))
if scenario=='change' and role=='sonnet': (home/'project/a.txt').write_text('user edit\n')
if scenario=='spec-change' and role=='sonnet': (home/'checks.json').write_text('{}')
if scenario=='change-policy' and role=='sonnet':
    (home/'.codex/skills/writing-for-agents/references/software-terms.md').write_text('changed')
name=packet['scope'][0]
if scenario=='parallel' and role=='sonnet':
    (home/(name+'.started')).touch()
    for _ in range(90):
        if len(list(home.glob('*.started')))>=3: break
        time.sleep(.025)
    else:sys.exit(4)
    if name=='a.txt':time.sleep(.4)
if scenario=='parallel' and role=='fable':
    assert len(packet['scope'])==4 and all(packet['sources'][p]=='draft\n' for p in packet['scope'])
    assert 'OPUS_VERDICT_SENTINEL' not in json.dumps(packet)
    assert [x['group'] for x in json.loads(packet['diffs'][-1])['checks']]==['01-focused','02-focused','03-focused','04-focused','integrated']
verdict = 'READY' if role=='sonnet' else 'PASS'
diff=''
if text:
    if role!='sonnet':
        assert 'original proposal' in json.dumps(packet)
        assert 'NONDELIVERABLE' not in json.dumps(packet)
    if role=='opus':verdict='FIXED'
    detail='original proposal' if role=='sonnet' else 'original proposal with a correction'
    if verdict!='PASS' and scenario!='missing-design':
        detail='NONDELIVERABLE\n<deliverable>\n'+detail+'\n</deliverable>\nNONDELIVERABLE'
else:
    detail='OPUS_VERDICT_SENTINEL' if role=='opus' else 'checked the relevant examples'
    if role=='sonnet':
        assert packet['sources'][name].startswith('old')
        diff=f'--- a/{name}\n+++ b/{name}\n@@ -1 +1 @@\n-old\n+draft\n'
        if scenario in ('recount','ambiguous'): diff=diff.replace('-1 +1','-7,4 +8,3')
        if scenario=='misplaced':diff=diff.replace('-1 +1','-7 +7')
        if scenario=='badpath':diff=diff.replace(name,'../secret')
        if scenario=='blocked':verdict,diff='BLOCKED',''
        if scenario=='missing':diff=''
        if scenario=='promote':verdict='ESCALATE'
        if scenario=='add-delete':diff+='--- /dev/null\n+++ b/new.txt\n@@ -0,0 +1 @@\n+new\n--- a/remove.txt\n+++ /dev/null\n@@ -1 +0,0 @@\n-gone\n'
    if role=='opus' and scenario in ('fix', 'fix-timeout'):
        assert ('expected final' if scenario=='fix' else 'timeout') in json.dumps(packet).lower()
        verdict='FIXED'
        diff=f'--- a/{name}\n+++ b/{name}\n@@ -1 +1 @@\n-draft\n+final\n'
    if role=='fable' and scenario in ('fable-fix','recheck'):
        if scenario=='recheck':
            assert 'recheck_delta' in json.dumps(packet) and 'change_from_base' not in json.dumps(packet)
            assert packet['sources'][name]=='manual\n'
        if packet['sources'][name]=='draft\n':
            verdict='FIXED'
            diff=f'--- a/{name}\n+++ b/{name}\n@@ -1 +1 @@\n-draft\n+final\n'
    if scenario=='falsepass' and role=='opus':verdict='FIXED'
    if scenario=='promote-opus' and role=='opus':verdict='ESCALATE'
if scenario=='text-code':diff='unexpected change'
if scenario=='ambiguous-response':verdict='LIKELY'
emit(dict(type='assistant',message=dict(model=model,content=[dict(type='text',text='completed')])))
emit(dict(type='result',subtype='success',is_error=False,num_turns=2 if scenario=='extra' else 1,permission_denials=[],
          result=json.dumps(dict(explanation=verdict+' '+detail,diff=diff)),
          usage=dict(input_tokens=42,output_tokens=11),modelUsage={model:{}},total_cost_usd=.01))
"""


class Cascade(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='cascade-e2e-')
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        own = self.home / '.codex/skills/claude-collab/scripts'
        own.mkdir(parents=True)
        for module in ('bridge.py', 'cascade.py', 'candidate.py'):
            shutil.copyfile(SCRIPT.with_name(module), own / module)
        self.script = own / 'bridge.py'
        self.project = self.home / 'project'
        self.project.mkdir()
        self.cli = self.home / 'claude'
        self.cli.write_text('#!' + sys.executable + '\n' + FAKE)
        self.cli.chmod(0o700)
        refs = self.home / '.codex/skills/writing-for-agents/references'
        refs.mkdir(parents=True)
        (refs.parent / 'SKILL.md').write_text('Test')
        for n in ('controlled-english', 'ste-rule-map', 'software-terms'):
            (refs / (n + '.md')).write_text('Fixture ' + n)
        self.packets = []
        self.manifest = dict(support=['check.py'], focused=[], integrated=[], timeout=5)
        self.add_package('a.txt')
        (self.project / 'check.py').write_text(
            "import sys, pathlib\nassert 'LOCAL_ONLY_FIXTURE'\n"
            'if pathlib.Path(sys.argv[1]).read_text().strip()!=sys.argv[2]:\n'
            " print('CASCADE_FEEDBACK expected '+sys.argv[2]); sys.exit(1)\n"
        )
        self.env = dict(
            os.environ,
            HOME=str(self.home),
            TMPDIR=str(self.home),
            ANTHROPIC_API_KEY='fixture',
            OPENAI_API_KEY='fixture',
            PYTHONDONTWRITEBYTECODE='1',
        )
        self.case('normal')

    def add_package(self, name, goal='draft'):
        (self.project / name).write_text('old\n')
        pkt = dict(
            project_root=str(self.project),
            objective='Change the scoped text.',
            acceptance_criteria=['Use expected content.'],
            scope=[name],
            skills=[],
            sources=[],
            diffs=[],
            project_instructions=[],
            uncertainties=[],
        )
        p = self.home / (name + '.json')
        p.write_text(json.dumps(pkt))
        self.packets.append(p)
        self.manifest['focused'].append([[sys.executable, '-IB', 'check.py', name, goal]])

    def case(self, name):
        (self.home / 'scenario').write_text(name)

    def invocation(self, route='standard', mode='patch', options=()):
        checkfile = self.home / 'checks.json'
        checkfile.write_text(json.dumps(self.manifest))
        cmd = [
            sys.executable,
            '-B',
            str(self.script),
            '--claude-bin',
            str(self.cli),
            'cascade',
            '--route',
            route,
            '--mode',
            mode,
        ]
        for p in self.packets:
            cmd.extend(['--packet', str(p)])
        if mode == 'patch':
            cmd.extend(['--checks', str(checkfile)])
        return [*cmd, *options]

    def calls(self):
        p = self.home / 'calls'
        return p.read_text().splitlines() if p.exists() else []

    def models(self):
        return [v for v in self.calls() if v not in ('auth', 'usage')]

    def run_case(self, route='standard', mode='patch', *, options=(), ok=True):
        cmd = self.invocation(route, mode, options)
        p = subprocess.run(cmd, capture_output=True, text=True, env=self.env, timeout=27)
        self.assertEqual(p.returncode == 0, ok, (p.stdout, p.stderr[-550:]))
        self.assertNotIn('LOCAL_ONLY_FIXTURE', p.stdout + p.stderr)
        summary = json.loads(p.stdout)
        if 'artifact' in summary:
            self.out = Path(summary['artifact'])
            self.assertEqual(self.out.stat().st_mode & 0o077, 0)
            self.status = json.loads((self.out / 'status.json').read_text())
            self.assertEqual(self.status['status'], summary['status'])
        return summary

    def test_preflight_has_no_cli(self):
        self.assertEqual(self.run_case(options=['--preflight'])['status'], 'PREFLIGHT_OK')
        self.assertEqual(self.calls(), [])

    def test_standard_and_header_recovery(self):
        self.case('recount')
        self.assertEqual(self.run_case()['status'], 'READY_FOR_ASTRA')
        self.assertEqual(self.models(), ['sonnet', 'opus'])
        self.assertGreaterEqual(self.calls().count('auth'), 2)
        self.assertGreaterEqual(self.calls().count('usage'), 2)
        self.assertIn('+draft', (self.out / 'candidate.diff').read_text())
        self.assertIn('"recounted": true', (self.out / '01-sonnet/status.json').read_text())
        self.assertFalse(self.status['applied'])
        self.assertEqual((self.project / 'a.txt').read_text(), 'old\n')
        self.assertTrue(all(v['passed'] for v in self.status['checks']))
        self.assertFalse(any(p.name == '.git' for p in self.home.rglob('.git')))
        self.assertEqual(self.status['baseline_checks'][0]['exit'], 1)
        self.assertEqual(json.loads((self.out / 'commands.json').read_text()), self.manifest)
        self.assertEqual(self.status['stages'][0]['role'], 'sonnet')

    def test_check_runner_breaks_before_request(self):
        (self.project / 'check.py').write_text('raise SystemExit(2)\n')
        result = self.run_case('complex', ok=False)
        self.assertEqual(result['failure_reason'], 'check_runner_failed')
        self.assertEqual(self.models(), [])

    def test_draft_check_timeout_reaches_reviewer_and_never_passes(self):
        self.manifest['timeout'] = 0.6
        script = self.project / 'check.py'
        script.write_text(
            'from pathlib import Path\nimport time\n'
            "if Path('a.txt').read_text().strip() == 'draft': time.sleep(8)\n"
        )
        result = self.run_case(ok=False)
        self.assertEqual(self.models(), ['sonnet', 'opus'])
        self.assertEqual(result['status'], 'CHECKS_FAILED')
        self.assertFalse(self.status['checks'][0]['passed'])
        self.assertIn('timeout', str(self.status['checks'][0]).lower())
        self.assertEqual((self.project / 'a.txt').read_text(), 'old\n')
        self.case('fix-timeout')
        self.assertEqual(self.run_case()['status'], 'READY_FOR_ASTRA')
        self.assertEqual(self.models(), ['sonnet', 'opus', 'sonnet', 'opus'])
        self.assertIn('+final', (self.out / 'candidate.diff').read_text())
        self.assertTrue(self.status['checks'][0]['passed'])

    def test_baseline_check_timeout_stops_before_requests(self):
        self.manifest['timeout'] = 0.5
        (self.project / 'check.py').write_text('import time\ntime.sleep(8)\n')
        result = self.run_case('complex', ok=False)
        self.assertEqual(result['status'], 'FAILED')
        self.assertEqual(self.models(), [])

    def test_check_feedback_has_provenance(self):
        self.run_case()
        info = json.loads((self.out / '01-opus/progress.json').read_text())
        self.assertEqual(info['stage'], '01-opus')
        self.assertEqual(info['route'], 'standard')
        self.assertEqual(info['checks'], {'passed': 1, 'total': 1})

    def test_policy_change_stops_inflight_work(self):
        self.case('change-policy')
        result = self.run_case('complex', ok=False)
        self.assertEqual(result['failure_reason'], 'stale_instructions')
        self.assertEqual(self.models(), ['sonnet'])

    def test_ambiguous_wrong_coordinate(self):
        self.case('misplaced')
        (self.project / 'a.txt').write_text('old\nold\n')
        self.run_case(ok=False)
        self.assertEqual(self.models(), ['sonnet'])

    def test_resumed_traffic_excludes_cached_work(self):
        self.case('quota')
        self.run_case('complex', ok=False)
        original = self.out
        self.case('normal')
        self.run_case('complex', options=['--resume', str(original)])
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable'])
        self.assertEqual(self.status['traffic']['live_requests'], 1)
        self.assertEqual(self.status['traffic']['reused_stages'], 2)
        self.assertEqual(self.status['traffic']['usage']['input_tokens'], 42)
        self.assertEqual(self.status['traffic']['api_estimate_usd'], 0.01)

    def test_stale_command_file(self):
        self.case('spec-change')
        result = self.run_case('complex', ok=False)
        self.assertEqual(result['failure_reason'], 'stale_check_spec')
        self.assertEqual(self.models(), ['sonnet'])

    def test_design_only_returns_deliverable(self):
        self.run_case('complex', 'design')
        self.assertEqual(
            (self.out / 'answer.txt').read_text().strip(), 'original proposal with a correction'
        )
        self.case('missing-design')
        result = self.run_case('complex', 'design', ok=False)
        self.assertEqual(result['failure_reason'], 'invalid_deliverable')

    def test_resume_interrupted_recheck(self):
        self.run_case('complex')
        patch = self.home / 'fix.diff'
        patch.write_text('--- a/a.txt\n+++ b/a.txt\n@@ -1 +1 @@\n-draft\n+manual\n')
        self.case('quota')
        result = self.run_case(
            'complex', options=['--resume', str(self.out), '--recheck', str(patch)], ok=False
        )
        self.assertEqual(result['status'], 'PENDING_FABLE')
        self.case('recheck')
        result = self.run_case('complex', options=['--resume', str(self.out)], ok=False)
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable', 'fable'])
        self.assertEqual(result['status'], 'CHECKS_FAILED')
        self.assertIn('+manual', (self.out / 'candidate.diff').read_text())
        self.assertEqual(self.status['fable_sha256'], self.status['candidate_sha256'])

    def test_failed_recheck_start_cannot_discard_the_delta(self):
        self.run_case('complex')
        original = self.out
        patch = self.home / 'fix.diff'
        patch.write_text('--- a/a.txt\n+++ b/a.txt\n@@ -1 +1 @@\n-draft\n+manual\n')
        options = ['--resume', str(original), '--recheck', str(patch)]
        self.case('old')
        self.assertEqual(
            self.run_case('complex', options=options, ok=False)['failure_reason'], 'unsupported_cli'
        )
        self.case('normal')
        self.run_case('complex', options=['--resume', str(self.out)], ok=False)
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable'])
        self.case('recheck')
        result = self.run_case('complex', options=options, ok=False)
        self.assertEqual(result['status'], 'CHECKS_FAILED')
        self.assertIn('+manual', (self.out / 'candidate.diff').read_text())
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable', 'fable'])

    def test_rejected_downgrade_is_never_a_checkpoint(self):
        self.case('quota')
        self.assertEqual(self.run_case('complex', ok=False)['status'], 'PENDING_FABLE')
        original = self.out
        self.case('normal')
        for _ in range(3):
            self.run_case('standard', options=['--resume', str(self.out)], ok=False)
            self.assertEqual(self.models(), ['sonnet', 'opus'])
        self.run_case('complex', options=['--resume', str(original)])
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable'])
        self.assertEqual(self.status['fable_sha256'], self.status['candidate_sha256'])

    def test_resume_preflight_does_not_replace_checkpoint(self):
        self.run_case('complex')
        original = self.out
        self.run_case('complex', options=['--resume', str(original), '--preflight'])
        self.run_case('complex', options=['--resume', str(self.out)], ok=False)
        self.run_case('complex', options=['--resume', str(original)])
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable'])

    def test_unrelated_edit_blocks_recheck(self):
        self.run_case('complex')
        prior = self.out
        patch = self.home / 'fix.diff'
        patch.write_text('--- a/a.txt\n+++ b/a.txt\n@@ -1 +1 @@\n-draft\n+manual\n')
        self.case('quota')
        self.run_case('complex', options=['--resume', str(prior), '--recheck', str(patch)], ok=False)
        (self.out / 'recheck.diff').write_text('changed')
        self.case('normal')
        self.run_case('complex', options=['--resume', str(self.out)], ok=False)
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable'])

    def test_finder_fixes_in_place(self):
        for case, route, expected in [
            ('fix', 'standard', ['sonnet', 'opus']),
            ('fable-fix', 'complex', ['sonnet', 'opus', 'fable']),
        ]:
            with self.subTest(case=case):
                self.case(case)
                self.manifest['focused'][0][0][-1] = 'final'
                before = len(self.models())
                self.run_case(route)
                self.assertEqual(self.models()[before:], expected)
                self.assertIn('+final', (self.out / 'candidate.diff').read_text())
                self.assertNotIn('+draft', (self.out / 'candidate.diff').read_text())
                if route == 'complex':
                    self.assertEqual(self.status['fable_sha256'], self.status['candidate_sha256'])

    def test_promotion(self):
        for case in ('promote', 'promote-opus'):
            self.case(case)
            before = len(self.models())
            self.run_case()
            self.assertEqual(self.models()[before:], ['sonnet', 'opus', 'fable'])
            self.assertEqual(self.status['route'], 'complex')

    def test_parallel_group(self):
        self.case('parallel')
        for name in ('b.txt', 'c.txt', 'd.txt'):
            self.add_package(name)
        self.manifest['integrated'] = [[sys.executable, '-IB', 'check.py', 'a.txt', 'draft']]
        self.run_case('complex')
        self.assertEqual(self.models().count('sonnet'), 4)
        self.assertEqual(self.models().count('opus'), 4)
        self.assertEqual(self.models()[-1], 'fable')
        self.assertEqual(self.models().count('fable'), 1)
        self.assertGreaterEqual(self.models().index('opus'), 3)
        self.assertEqual(self.models()[:3], ['sonnet'] * 3)
        self.assertEqual(self.models()[3], 'opus')

    def test_design_and_readonly(self):
        self.case('memory')
        cmd = self.invocation('complex', 'design', options=['--read-only'])
        cmd[cmd.index('--packet') + 1] = '-'
        before = {str(p): p.read_bytes() for p in self.home.rglob('*') if p.is_file()}
        p = subprocess.run(
            cmd,
            input=self.packets[0].read_text(),
            capture_output=True,
            text=True,
            env=self.env,
            timeout=15,
        )
        self.assertEqual(p.returncode, 0, p.stderr[-520:] + p.stdout[:380])
        result = json.loads(p.stdout)
        self.assertNotIn('artifact', result)
        self.assertIn('original proposal with a correction', result['text'])
        self.assertEqual([s['role'] for s in result['stages']], ['sonnet', 'opus', 'fable'])
        self.assertEqual(before, {str(p): p.read_bytes() for p in self.home.rglob('*') if p.is_file()})
        self.assertFalse(any(self.home.rglob('.state')))

    def test_review_and_illegal_edit(self):
        self.run_case('complex', 'review')
        self.assertIn('with a correction', (self.out / 'answer.txt').read_text())
        self.case('text-code')
        self.run_case('complex', 'review', ok=False)
        self.assertNotIn('artifact', self.run_case(mode='patch', options=['--read-only'], ok=False))

    def test_resume_exact_stage(self):
        self.case('quota')
        self.assertEqual(self.run_case('complex', ok=False)['status'], 'PENDING_FABLE')
        self.assertEqual(self.models(), ['sonnet', 'opus'])
        self.assertTrue((self.out / 'candidate.diff').exists())
        self.case('normal')
        checkpoint = self.out
        self.run_case('complex', options=['--resume', str(checkpoint)])
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable'])
        self.assertEqual(self.status['candidate_sha256'], self.status['fable_sha256'])
        (self.project / 'a.txt').write_text('new baseline\n')
        self.run_case('complex', options=['--resume', str(checkpoint)], ok=False)
        self.assertEqual(len(self.models()), 3)

    def test_no_downgrade_and_changed_checks(self):
        self.case('quota')
        self.run_case('complex', ok=False)
        old = self.out
        self.run_case('standard', options=['--resume', str(old)], ok=False)
        self.manifest['focused'][0][0][-1] = 'different'
        self.run_case('complex', options=['--resume', str(old)], ok=False)
        self.assertEqual(self.models(), ['sonnet', 'opus'])

    def test_standard_to_complex_reuses_work(self):
        self.run_case()
        self.run_case('complex', options=['--resume', str(self.out)])
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable'])

    def test_recheck_current_revision(self):
        self.case('fable-fix')
        self.manifest['focused'][0][0][-1] = 'final'
        self.run_case('complex')
        prior = self.out
        patch = self.home / 'repair.diff'
        patch.write_text('--- a/a.txt\n+++ b/a.txt\n@@ -1 +1 @@\n-final\n+manual\n')
        self.case('recheck')
        self.run_case('complex', options=['--resume', str(prior), '--recheck', str(patch)], ok=False)
        self.assertEqual(self.models(), ['sonnet', 'opus', 'fable', 'fable'])
        self.assertNotEqual(self.status['status'], 'READY_FOR_ASTRA')

    def test_fable_failures(self):
        for case in ('wrong', 'unknown'):
            self.case(case)
            before = len(self.models())
            result = self.run_case('complex', ok=False)
            self.assertEqual(result['status'], 'PENDING_FABLE')
            self.assertNotIn('fable_sha256', self.status)
            self.assertEqual(len(self.models()) - before, 3 if case == 'wrong' else 2)

    def test_prevent_dispatch(self):
        for case in ('old', 'paid', 'key', 'full', 'badmeter', 'session-full'):
            self.case(case)
            self.run_case(ok=False)
            self.assertEqual(self.models(), [])

    def test_invalid_responses(self):
        for case in (
            'tools',
            'extra',
            'missing',
            'badpath',
            'blocked',
            'falsepass',
            'bad-json',
            'older',
            'ambiguous-response',
        ):
            with self.subTest(case=case):
                self.case(case)
                result = self.run_case(ok=False)
                self.assertNotEqual(result['status'], 'READY_FOR_ASTRA')
                self.assertEqual((self.project / 'a.txt').read_text(), 'old\n')
        self.case('ambiguous')
        (self.project / 'a.txt').write_text('old\nold\n')
        self.run_case(ok=False)

    def test_stale(self):
        self.case('change')
        self.run_case(ok=False)
        self.assertEqual((self.project / 'a.txt').read_text(), 'user edit\n')
        self.assertEqual(self.models(), ['sonnet'])

    def test_failure_is_visible(self):
        self.manifest['focused'][0][0][-1] = 'final'
        self.run_case(ok=False)
        self.assertEqual(self.status['status'], 'CHECKS_FAILED')
        self.assertEqual(self.models(), ['sonnet', 'opus'])

    def test_bad_inputs(self):
        self.packets.append(self.packets[0])
        self.manifest['focused'] *= 2
        self.run_case(ok=False)
        self.packets.pop()
        self.manifest['focused'].pop()
        self.manifest['support'].append('a.txt')
        self.run_case(ok=False)
        self.manifest['support'].pop()
        for val in ('.env', '../escape'):
            self.manifest['support'].append(val)
            self.run_case(ok=False)
            self.manifest['support'].pop()
        # A legal packet can exceed the limit after mandatory instructions are bundled.
        spec = self.packets[0].read_text()
        self.packets[0].write_text(
            spec.replace('Change the scoped text.', 'x' * (256 * 1024 - len(spec) - 64))
        )
        self.assertLess(self.packets[0].stat().st_size, 256 * 1024)
        result = self.run_case(ok=False)
        self.assertEqual(result['failure_reason'], 'packet_too_large')
        self.assertGreater(result['packet_size']['total_bytes'], result['packet_size']['limit_bytes'])
        self.assertIn('communication_policy', result['packet_size']['section_bytes'])
        self.assertEqual(self.models(), [])

    def test_isolation_and_cross_reads(self):
        test = self.project / 'check.py'
        test.write_text(
            'import pathlib,os,sys,socket\n'
            "assert not os.getenv('ANTHROPIC_API_KEY') and not os.getenv('OPENAI_API_KEY')\n"
            'try: pathlib.Path(' + repr(str(test)) + ').read_bytes()\n'
            'except PermissionError: pass\n'
            'else: sys.exit(3)\n'
            "try: pathlib.Path('a.txt').write_text('must not change')\n"
            'except PermissionError: pass\n'
            'else: sys.exit(4)\n'
            "try: socket.socket().bind(('127.0.0.1',0))\n"
            'except OSError: pass\n'
            'else: sys.exit(5)\n'
        )
        self.run_case()
        self.add_package('b.txt')
        data = json.loads(self.packets[1].read_text())
        data['sources'] = ['a.txt']
        self.packets[1].write_text(json.dumps(data))
        self.manifest['integrated'] = self.manifest['focused'][0]
        self.run_case(ok=False)
        self.assertEqual(self.models(), ['sonnet', 'opus'])

    def test_unavailable_check(self):
        self.manifest['focused'][0][0][0] = '/missing/command'
        self.run_case(ok=False)
        self.assertFalse(self.models())

    def test_changed_evidence(self):
        self.case('quota')
        self.run_case('complex', ok=False)
        prior = self.out
        (prior / 'candidate.diff').write_text('tampered')
        self.case('normal')
        self.run_case('complex', options=['--resume', str(prior)], ok=False)
        self.assertEqual(self.models(), ['sonnet', 'opus'])

    def test_invalid_budget(self):
        self.run_case(options=['--idle-timeout', 'nan'], ok=False)
        self.assertFalse(self.models())

    def test_add_and_delete(self):
        self.case('add-delete')
        (self.project / 'remove.txt').write_text('gone\n')
        spec = json.loads(self.packets[0].read_text())
        spec['scope'] += ['new.txt', 'remove.txt']
        self.packets[0].write_text(json.dumps(spec))
        self.run_case()
        self.assertIn('+++ b/new.txt', (self.out / 'candidate.diff').read_text())
        self.assertIn('--- a/remove.txt', (self.out / 'candidate.diff').read_text())

    def test_timeout_and_cancel(self):
        self.case('hang')
        result = self.run_case(options=['--idle-timeout', '0.35'], ok=False)
        self.assertEqual(result['failure_reason'], 'inactivity_timeout')
        self.assertEqual(self.models(), ['sonnet'])
        proc = subprocess.Popen(
            self.invocation(), env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        until = time.monotonic() + 7
        while len(self.models()) < 2 and time.monotonic() < until:
            time.sleep(0.02)
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=6)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(json.loads(out)['status'], 'CANCELLED')


if __name__ == '__main__':
    unittest.main(verbosity=2)
