#!/usr/bin/env python3
"""Check the saved routing contract. This check does not dispatch models.

Run with Python 3.11+ and an optional private baseline directory:
python3.12 tests/check_normal_policy.py --live ~/.codex --baseline /tmp/<baseline>
"""
import argparse
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = 'PROFILE: ASTRA_CASCADE'
READ_ONLY_ASTRA_ROLES = ('astra_planner_high', 'astra_reviewer_high')
FALLBACK_ROLE = 'astra_fallback_high'
NORMAL_ROLES = ('sol_implementer_high', *READ_ONLY_ASTRA_ROLES, FALLBACK_ROLE)
EXPERIMENTS = {
    'jev-routing-adviser': 'Jev routing-adviser shadow experiment',
    'terra-astra-plan-build': 'Terra-Astra plan/build experiment',
    'astra-luna-nested-astra': 'Astra-Luna nested Astra experiment',
    'astra-sol-research': 'Astra-Sol research profile',
    'astra-terra-standard': 'Astra-Terra Standard comparison profile',
    'terra-luna-sol-astra': 'Terra-Luna-Sol-Astra experiment',
    'luna-terra-context-sol-astra': 'Luna-Terra-context-Sol-Astra experiment',
    'luna-astra-implementer': 'Luna-Astra implementer experiment',
    'luna-sol-astra-escalation': 'Luna-Sol-Astra escalation experiment',
}
CONCURRENCY_CLAUSES = (
    'Allow up to six active children and at most 128 retained native children per ordinary session.',
    'Count active children across tasks. Never start a seventh active child.',
    'Run concurrent children only for independent packages with non-overlapping write scopes and no unresolved interface dependencies.',
    'Keep dependent packages and competing writes sequential.',
    'Do not run a reviewer concurrently with implementation or repair of the changes under review.',
    'Keep each implementation owner idle during review and acceptance of its package.',
)

# Check both ordinary instruction layers. Opt-in experiments have separate rules.
CASCADE_SCENARIOS = {
    'default': (MARKER, 'Standard is the default for substantive software work.', 'bridge.py cascade'),
    'v2 dispatch': ('bridge.py cascade --v2', 'Keep existing v1 operations on v1.'),
    'bounded work': ('Use Direct for a small, self-contained change with an established contract and fast, reliable checks.',
                     'Risk takes precedence over size.'),
    'fast direct': ('Use Fast Direct within Direct', 'Keep the current model, effort and tier.',
                    'Skip worker setup and task packets.', 'Batch independent reads', 'Reuse existing checks',
                    'Before production edits, cover material gaps in the tests.', 'one pass when practical',
                    'Group independent acceptance checks', 'Capture required evidence', 'Preserve every required check.',
                    'Fast Direct adds no turn, time or repair limit.', 'If scope or risk grows, reassess the route'),
    'project tests': ('Before Fable, run the relevant project checks on the combined candidate.',
                      'Source inspection alone cannot replace a build or behavior test.', 'PENDING_PROJECT_CHECKS'),
    'repairs': ('Group related repairs before the next review.', 'Use --repair before the first Fable review.',
                'Use --recheck for later material changes.', 'changed files and connected contracts'),
    'overlap': ('While Claude works, prepare independent inputs or tests.', 'Use one command for validation and dispatch.'),
    'root ownership': ('Astra owns scope, acceptance tests, integration, and final acceptance.',),
    'direct': ('Use Direct for small, obvious, low-risk tasks without workers.', 'Honor direct-only requests.'),
    'privacy': ('Never send local-only or restricted material to Claude.', 'No API fallback or paid overages.'),
    'standard': ('In Standard, Sonnet drafts. Opus reviews and fixes.', 'Set acceptance criteria before implementation.'),
    'complex': ('In Complex, Sonnet drafts. Opus reviews and fixes. Fable must review the combined result before Astra accepts.',
                'Risk takes precedence over size.', 'PENDING_FABLE', 'Do not downgrade Complex.'),
    'parallel': ('Run up to three independent Claude requests concurrently.', 'Never overlap native and Claude work on the same task.'),
    'stages': ('The reviewer fixes confirmed defects in the same response.', 'Do not run a reciprocal review loop.'),
    'plan review': ('--read-only', 'design or review', 'Do not apply a patch in Plan Mode.'),
    'native': ('Use native collaboration only for explicit requests or named experiments.', 'Evaluate time and usage separately.'),
    'unavailable': ('If an optional role or slot is unavailable, report it and continue directly within scope.',),
    'plan mode': ('In Plan Mode, stop after the plan.', 'Do not edit files or start implementation implicitly.'),
    'normal execution': ('Outside Plan Mode, continue authorized implementation without an extra approval step.',),
}

STALE_ROOT_ROUTING = (
    'PROFILE: ASTRA_DIRECT', 'Astra works directly by default.', 'Do not request Claude automatically. Companion calls',
    'Companion calls require an explicit Claude request', 'Automatic routing does not invoke this helper.',
    'Automatic skill selection excludes all automatic Claude requests',
)
STALE_NATIVE_ROUTING = (
    'PROFILE: TERRA_ASTRA_SOL_REVIEW', 'All normal code changes',
    'Assign normal code changes', 'assign normal code packages to Sol',
    'Small obvious code edits use Sol', 'assign only the software package to Sol',
    'delegate substantive read-only technical review and debugging to Sol',
    'root evidence -> Astra High plan', 'use the complete sequence',
    'request root-dispatched Astra High read-only review',
    'required Astra High review', 'dispatch the Astra High read-only review',
    'use the same Astra reviewer for a focused recheck',
    'reserve only the planner slot', 'Preflight retained capacity before the planned route',
    'stop before implementation and report the missing capacity',
    'Start a Delegated task with one wave', 'Use **Astra implementation fallback** when',
    'Use the **Astra implementation fallback** when',
    'If a required planned stage is unavailable', 'Use the planned route for',
    'Send each repair group to the current owner', 'Send new in-scope failures to the current owner',
)


def check_no_forced_dispatch(*texts, native_child=False):
    for text in texts:
        normalized = ' '.join(text.split()).casefold()
        forbidden = STALE_NATIVE_ROUTING if native_child else STALE_ROOT_ROUTING + STALE_NATIVE_ROUTING
        for stale in forbidden:
            assert stale.casefold() not in normalized, stale


def check_routing_regressions():
    for stale in STALE_ROOT_ROUTING + STALE_NATIVE_ROUTING:
        try:
            check_no_forced_dispatch(MARKER + ' ' + stale)
        except AssertionError:
            continue
        raise AssertionError(f'forced dispatch accepted: {stale}')


CONTINUATION_SCENARIOS = {
    'collect a repair group': ('Run all feasible relevant checks before sending a repair group.',
                               'Group confirmed in-scope failures by current owner.'),
    'record a blocked check': ('Record each blocked check, its blocker, and the affected acceptance criteria.',
                              'Continue independent authorized work when a check or package is blocked.'),
    'optional repair': ('Apply the benefit test before each worker follow-up.',
                        'If direct repair is preferable, wait for the owner to stop writing before taking over.',
                        'Handle new in-scope failures even after an earlier repair passes.'),
    'invalidate stale evidence': ('Record review findings and check results against the revision or diff they examine.',
                                  'Invalidate evidence affected by changes to the code, inputs, or environment.',
                                  'Repeat affected checks after changes',
                                  'If a further review meets the delegation criteria, reuse the same reviewer.'),
    'reassess a repeated unchanged failure': ('If the same failure recurs without meaningful new evidence or a justified new approach, reassess before retrying.',),
    'prevent false completion': ('Report unmet criteria and blockers.', 'Claim acceptance only when current evidence supports all required criteria.'),
}


def check_scenarios(text, scenarios):
    text = ' '.join(text.split())
    for scenario, phrases in scenarios.items():
        for phrase in phrases:
            assert phrase in text, (scenario, phrase)


def check_no_repair_cap(*normal_texts):
    for text in normal_texts:
        for stale in (r'\b(?:at most |its )?one (?:ordinary |evidence-backed )?repair\b',
                      r'\bat most one ordinary (?:Sol |Astra )?repair\b',
                      r'\bonly after (?:one |an )?evidence-backed (?:ordinary )?Sol repair\b',
                      r'\bthe one permitted repair\b', r"\broot's one repair\b"):
            assert not re.search(stale, ' '.join(text.split()), re.IGNORECASE), stale


def check_concurrency(text):
    for clause in CONCURRENCY_CLAUSES:
        assert clause in text, clause
    for stale in ('one active child', 'one-active-child', 'previous active child finishes',
                  'after the previous owner finishes'):
        assert stale not in text, stale


def check_concurrency_regressions():
    contract = '\n'.join(CONCURRENCY_CLAUSES)
    check_concurrency(contract)
    # The saved policy permits up to six independent active packages.
    assert 'up to six active children' in contract
    invalid = [contract.replace('up to six', f'up to {limit}') for limit in ('one', 'three', 'seven')]
    invalid.append(contract.replace('128 retained', '32 retained'))
    invalid.extend(contract.replace(clause, '') for clause in CONCURRENCY_CLAUSES)
    for changed in invalid:
        try:
            check_concurrency(changed)
        except AssertionError:
            continue
        raise AssertionError('concurrency regression was not detected')


def check_no_legacy_review(text):
    for stale in ('TERRA_SOL_CLAUDE_REVIEW', 'Claude completion review',
                  '-claude-review', 'Normal completion review',
                  'named normal policy completion review', 'synchronous completion review'):
        assert stale not in text, stale


def read_config(path):
    return tomllib.loads(path.read_text())


def section(text, heading):
    return text.split('## ' + heading + '\n', 1)[1].split('\n## ', 1)[0]


def check_experiments(base, policy, developer):
    directory = base / 'experiments'
    assert '[experiment index](experiments/README.md)' in policy
    assert 'active root developer instructions' in policy
    assert 'For normal work, skip the experiment files.' in policy
    index = (directory / 'README.md').read_text()
    assert 'EXPERIMENT:' not in policy + developer
    assert 'PROFILE: ASTRA_TERRA_STANDARD' not in policy + developer
    assert MARKER not in index
    rows = re.findall(r'^\| `((?:EXPERIMENT|PROFILE): [A-Z_]+)` \| \[[^]]+\]\(([^)]+)\) \|$', index, re.M)
    assert len(rows) == len(EXPERIMENTS)
    for name, title in EXPERIMENTS.items():
        prefix = 'PROFILE' if name == 'astra-terra-standard' else 'EXPERIMENT'
        marker = f"{prefix}: {name.upper().replace('-', '_')}"
        assert (marker, f'{name}.md') in rows, name
        assert f'## {title}\n' not in policy, name
        document = (directory / f'{name}.md').read_text()
        assert document.startswith(f'# {title}\n') and marker in document, name
        overlay = base / f'{name}.config.toml'
        if overlay.exists():
            assert read_config(overlay)['developer_instructions'].splitlines()[0] == marker, name
    assert '## Context Packet contract\n' in policy
    for role in ('astra_builder_nested', 'luna_evidence_collector_fast', 'terra_context_compactor_fast'):
        assert f'| `{role}` |' in index and f'| `{role}` |' not in policy, role
    for heading in ('Sol research-slot policy', 'Senior Executor Escalation Gate', 'Senior Executor capsule', 'Tester capsule'):
        assert heading in index and heading not in policy, heading


def check_claude_calls(text):
    assert 'No fixed request or retry count applies.' in text
    assert 'including review after fixes' in text
    for cap in ('two calls total per package', 'two-call budget',
                'one request per package', 'one initial request plus at most one',
                'at most one concrete retry', 'one focused repair request',
                'retry allowance above', 'same remaining allowance',
                'Do not request another review merely because',
                'No automatic second review after confirmed fixes',
                'no automatic second review after fixes'):
        assert cap not in text, cap


def check_tree(base):
    config = read_config(base / 'config.toml')
    policy = (base / 'AGENTS.md').read_text()
    check_no_legacy_review(policy)
    # Persisted UI overrides are user choices. Baseline checks preserve their exact values.
    assert all(isinstance(config.get(key), str) and config[key] for key in ('model', 'model_reasoning_effort'))
    assert isinstance(config.get('service_tier', 'default'), str) and config.get('service_tier', 'default')
    assert MARKER in policy and MARKER in config['developer_instructions']
    assert 'EXPERIMENT: SOL_HIGH_ASTRA_MEDIUM_XHIGH' not in policy + config['developer_instructions']
    assert not re.search(r'default\s+Sol\s+High\s+route', policy), 'stale normal default reference'
    assert 'single-child model-aware branch' not in policy, 'ambiguous child lifecycle reference'
    agents = config['agents']
    assert agents['max_concurrent_threads_per_session'] == 128 and agents['max_depth'] == 2
    assert (agents['default_subagent_model'], agents['default_subagent_reasoning_effort']) == ('gpt-6.2-sol', 'high')
    for name, value in agents.items():
        if isinstance(value, dict) and 'config_file' in value:
            role_path = base / value['config_file']
            role = read_config(role_path)
            assert name == role_path.stem == role.get('name', role_path.stem), name
    role = read_config(base / agents['sol_implementer_high']['config_file'])
    assert (role['model'], role['model_reasoning_effort'], role['service_tier']) == ('gpt-6.2-sol', 'high', 'default')
    assert {name for name in agents if name.startswith('astra')} == {*READ_ONLY_ASTRA_ROLES, FALLBACK_ROLE}
    for name in (*READ_ONLY_ASTRA_ROLES, FALLBACK_ROLE):
        astra = read_config(base / agents[name]['config_file'])
        assert (astra['model'], astra['model_reasoning_effort'], astra['service_tier']) == ('gpt-6.2-astra', 'high', 'default')
        instructions = astra['developer_instructions']
        for phrase in ('Do not spawn agents or use nested Codex.',
                       'The root owns final acceptance.', 'Do not request Claude automatically.'):
            assert phrase in instructions, (name, phrase)
        if name == FALLBACK_ROLE:
            assert astra['sandbox_mode'] == 'workspace-write'
            for phrase in ('after a failed Sol repair or a focused Sol attempt',
                           'materially hard unresolved implementation problem',
                           'smallest unresolved write scope', 'In Plan Mode',
                           'one lightweight focused check', 'Remain available for evidence-backed repairs'):
                assert phrase in instructions, (name, phrase)
        else:
            assert astra['sandbox_mode'] == 'read-only'
            assert 'Do not edit files.' in instructions, name
            if name == 'astra_reviewer_high':
                assert 'Tie each finding to the revision or diff under review.' in instructions
                assert 'Remain idle and available for focused rechecks' in instructions
        check_no_repair_cap(instructions)
    routes = section(policy, 'Routes')
    developer = config['developer_instructions']
    sol = role['developer_instructions']
    for text in (routes, developer):
        check_scenarios(text, CASCADE_SCENARIOS)
        assert 'claude-collab/references/cascade-v2.md' in text
        assert 'Keep the current inputs and write scope frozen.' in text
        assert 'Repeat affected project checks after corrections.' in text
        check_concurrency(text)
        assert 'Desktop and runtime overrides for model, reasoning, and service tier remain authoritative.' in text
        assert 'Count all descendants across tasks' in text
        assert 'Do not silently substitute another model.' in text
        assert 'Astra Fallback Slot: reserved' in text
        check_no_legacy_review(text)
    check_experiments(base, policy, developer)
    check_no_forced_dispatch(policy, developer)
    # Native children cannot invoke the automatic external route.
    assert 'Companion calls require an explicit Claude request' in sol
    assert 'bridge.py cascade' not in sol
    check_no_forced_dispatch(sol, native_child=True)
    assert 'gpt-6.3-astra' in section(policy, 'Root Selection, Reasoning, and Tier')
    assert 'One-off scripts and commands for a specific artifact' in routes
    assert 'Only the root can select an optional planner or reviewer.' in routes
    assert 'Do not spawn Sol from Sol.' in routes
    assert 'The same benefit test applies to each additional worker, review, and fallback.' in routes
    assert 'Do not request Claude automatically.' in sol
    assert 'The root decides whether a separate review would save time or usage.' in sol
    for phrase in ('Astra Fallback Slot: reserved', 'active higher-priority instructions',
                   'Native nested tools', 'Suspend writes', 'failure packet',
                   'failed Sol repair or a focused Sol attempt', 'Remain available for evidence-backed repairs'):
        assert phrase in sol, phrase
    for phrase in ('at most one fresh `astra_fallback_high` per Sol package',
                   'smallest unresolved write scope', 'expected and observed results',
                   'materially hard unresolved implementation problem', 'Count outstanding reservations',
                   'Suspend Sol writes', 'Do not delegate deeper.', 'native nested tools',
                   'Record whether Sol or the root dispatched Astra.', 'one lightweight focused check'):
        assert phrase in routes, phrase
    ownership = section(policy, 'Implementation and Repair Ownership')
    check_scenarios(ownership, CONTINUATION_SCENARIOS)
    check_no_repair_cap(routes, ownership, developer, sol)
    for phrase in ('Run all feasible relevant checks', 'Record blocked checks', 'current owner',
                   'Repeat affected checks', 'meaningful new evidence'):
        assert phrase in developer, phrase
    check_no_legacy_review(sol)
    for name in (*READ_ONLY_ASTRA_ROLES, FALLBACK_ROLE):
        assert f'| `{name}` | `gpt-6.2-astra` | `high` | `default` |' in policy
    assert 'Do not create a tester or an additional model-review child.' in policy
    assert 'Graphify code discovery' not in policy
    manual = section(policy, 'Shared skills and Claude requests')
    assert 'Manual requests require an explicit Claude request or `$claude-collab` invocation' in manual
    assert 'Only the root can authorize an automatic cascade.' in manual
    assert 'Never run the companion and a native child concurrently' in manual
    for path in ('skills/claude-collab/SKILL.md', 'skills/claude-collab/references/bridge.md'):
        text = (base / path).read_text()
        check_no_legacy_review(text)
        check_no_forced_dispatch(text)
        assert 'bridge.py cascade' in text and 'PENDING_FABLE' in text
        assert '--resume' in text and '--read-only' in text
        check_claude_calls(text)
        assert 'explicit Claude requests' in text
    assert 'allow_implicit_invocation: false' in (base / 'skills/claude-collab/agents/openai.yaml').read_text()
    bridge = base / 'skills/claude-collab'
    for path in ('SKILL.md', 'references/bridge.md'):
        doc = (bridge / path).read_text()
        assert 'bridge.py cascade --v2' in doc and 'cascade-v2.md' in doc
    procedure = (bridge / 'references/cascade-v2.md').read_text()
    for token in ('--project-check integrated', '--project-result', '--context', '--repair', '--recheck',
                  'PENDING_PROJECT_CHECKS', 'PENDING_FABLE', 'CASCADE_FEEDBACK', '--read-only',
                  'fable_sha256', 'candidate_sha256', 'contract_sha256'):
        assert token in procedure, token
    assert (bridge / 'references/cascade.md').is_file()
    return config, policy


def check_preservation(baseline, live):
    for name, current in (('live', live), ('snapshot', ROOT / 'codex')):
        old = read_config(baseline / name / 'config.toml')
        new = read_config(current / 'config.toml')
        for cfg in (old, new):
            cfg.pop('developer_instructions')
        if name == 'snapshot' and old['model'] == 'gpt-6.1-terra':
            assert new['model'] == 'gpt-6.3-astra'
            old['model'] = new['model']
        assert old == new, name
        for role_path in (baseline / name / 'agents').glob('*.toml'):
            previous = read_config(role_path)
            updated = read_config(current / 'agents' / role_path.name)
            if role_path.stem == 'sol_implementer_high':
                for cfg in (previous, updated):
                    cfg.pop('description')
                    cfg.pop('developer_instructions')
            assert previous == updated, role_path.name
    before = (baseline / 'live/AGENTS.md').read_text()
    after = (live / 'AGENTS.md').read_text()
    protected = ['Controlled English', 'Ponytail compatibility', 'API Keys and Local Environment', 'Engineering Choices', 'Mandatory Slopo commit review', 'State machine review', 'Untangle before agent merges']
    assert before.split('All authorized companion requests have', 1)[1] == after.split('All authorized companion requests have', 1)[1]
    for heading in protected:
        assert section(before, heading) == section(after, heading), heading
    for text in (before, after):
        assert 'In the default route,' in section(text, 'Verification')
    assert (section(before, 'Verification').split('In the default route,')[0]
            == section(after, 'Verification').split('In the default route,')[0])
    for phrase in ('Never weaken assertions', 'Never claim an unrun check passed.'):
        assert phrase in section(after, 'Verification')
    for name, heading in EXPERIMENTS.items():
        relative = Path('experiments') / f'{name}.md'
        if f'## {heading}\n' in before:
            body = section(before, heading).split('### Context Packet contract')[0].strip()
            expected = f'# {heading}\n\n{body}\n'
        else:
            expected = (baseline / 'live' / relative).read_text()
        assert (live / relative).read_text() == expected, name
    index = Path('experiments/README.md')
    if (baseline / 'live' / index).is_file():
        assert (live / index).read_bytes() == (baseline / 'live' / index).read_bytes()
    else:
        # Compare every role, including the rows now stored with the named experiments.
        def role_rows(text):
            return sorted(line for line in text.splitlines() if line.startswith('| `') and ' | `gpt-' in line)
        assert role_rows(before) == role_rows(after + (live / index).read_text())
    for name, current in (('live', live), ('snapshot', ROOT / 'codex')):
        for profile in (baseline / name).glob('*config.toml'):
            if profile.name != 'config.toml':
                assert profile.read_bytes() == (current / profile.name).read_bytes(), profile.name
    new_skill = live / 'skills/claude-collab'
    for saved in (ROOT / 'codex/skills/claude-collab/scripts').glob('*.py'):
        assert saved.read_bytes() == (new_skill / 'scripts' / saved.name).read_bytes(), saved.name
    skill = (new_skill / 'SKILL.md').read_text()
    check_no_legacy_review(skill)
    assert 'allow_implicit_invocation: false' in (new_skill / 'agents/openai.yaml').read_text()
    check_claude_calls(skill)
    assert section((baseline / 'README.md').read_text(), 'Restore') == section((ROOT / 'README.md').read_text(), 'Restore')


def check_claude_instructions(live):
    personal = (ROOT / 'claude/CLAUDE.md').read_text()
    assert 'graphify' not in personal.lower()
    for reference in ('@../.codex/ponytail-policy.md',
                      '@../.codex/skills/writing-for-agents/references/controlled-english.md'):
        assert reference in personal, reference
    if live:
        assert (live.parent / '.claude/CLAUDE.md').read_text() == personal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', type=Path)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('run this check without Python optimization')
    check_concurrency_regressions()
    check_routing_regressions()
    check_no_legacy_review((ROOT / 'README.md').read_text())
    check_claude_calls((ROOT / 'README.md').read_text())
    snapshot_config, snapshot_policy = check_tree(ROOT / 'codex')
    assert snapshot_config['model'] == 'gpt-6.3-astra'
    if args.live:
        live_config, live_policy = check_tree(args.live)
        assert live_policy == snapshot_policy
        assert live_config['developer_instructions'] == snapshot_config['developer_instructions']
        for name in ('README', *EXPERIMENTS):
            relative = Path('experiments') / f'{name}.md'
            assert (args.live / relative).read_bytes() == (ROOT / 'codex' / relative).read_bytes(), name
        for file in (ROOT / 'codex/skills/claude-collab').rglob('*'):
            if file.is_file() and not {'.state', '__pycache__'}.intersection(file.parts):
                assert file.read_bytes() == (args.live / file.relative_to(ROOT / 'codex')).read_bytes(), file.name
        for name in NORMAL_ROLES:
            live_role = live_config['agents'][name]
            assert live_role == snapshot_config['agents'][name], name
            role_file = live_role['config_file']
            assert (args.live / role_file).read_bytes() == (ROOT / 'codex' / role_file).read_bytes(), name
    readme = (ROOT / 'README.md').read_text()
    normal_readme = section(readme, 'Orchestration model')
    check_no_repair_cap(normal_readme)
    check_no_forced_dispatch(readme.split('## Routing benchmark')[0])
    for phrase in (MARKER, 'PENDING_FABLE', 'Fast Direct', 'codex/experiments/README.md', 'Standard', 'Complex', 'time to a verified result', 'total Codex usage',
                   'astra_planner_high', 'astra_reviewer_high', FALLBACK_ROLE, 'Plan Mode',
                   '128 open child threads', 'up to six active children', 'Fresh sessions'):
        assert phrase in normal_readme, phrase
    if args.baseline:
        assert args.live, '--baseline requires --live'
        check_preservation(args.baseline, args.live)
    print('PASS: Cascade v2, project checks before Fable, scoped rechecks, Fast Direct, nine named profiles, roles and TOML')
    check_claude_instructions(args.live)
    print('PASS: personal Claude instructions' if args.live else 'PASS: snapshot Claude instruction references')


if __name__ == '__main__':
    main()
