# Cascade v2

Use `bridge.py cascade --v2` when the effective root instructions select Cascade v2.
For an operation that started without `--v2`, keep the [original procedure](cascade.md) and its checkpoint format.
Do not switch versions during recovery.

## Select the work

- For a small, low-risk change with a settled contract and a reliable test, use Direct.
  Run the test and inspect the change. Do not prepare a packet.
- For other substantive software work, use Standard. Sonnet drafts and Opus checks and corrects the draft.
- For material risk, use Complex even for a small change. Fable must review the combined candidate.
  A candidate is the complete proposed change before Astra applies it.
- Keep explicit route choices, privacy constraints, Plan Mode and named experiments.
  Never send local-only material, secrets, private data or unrelated files.

## Prepare and dispatch

1. Set the acceptance criteria. Record the baseline and the commands that will check the result.
2. Follow the [shared scope and input rules](cascade.md#select-the-scope).
   Use the [nine packet fields](bridge.md#packet-schema) and the [check manifest](cascade.md#prepare-inputs).
3. For a Complex patch, select the project checks below before dispatch.
   For a possible promotion, plan the same checks.
4. Inspect the outbound scope. Keep all required instructions and approved contracts.
   Each request must fit 256 KiB. Divide an oversized task by contract.
5. Combine preparation and dispatch when the inputs are known.
   A normal invocation validates its inputs. Use a separate `--preflight` only to diagnose or measure a packet.
6. While Claude works, prepare independent inputs or tests. Keep current inputs unchanged.
   For dependent work, wait for the interface decision or result.
7. With no independent work, wait for completion or a blocker. Use the private progress records for diagnostics.

Use one invocation with repeated `--packet` arguments for independent packages of one deliverable.
Respect the combined limit of three simultaneous Claude requests across the task.
Never overlap Claude and native workers on the same task.
Keep subscription authentication, the restricted CLI, version checks and progress supervision from the [shared procedure](cascade.md#run-the-sequence).
No credential file, paid fallback, additional permissions or billing change is permitted.

```sh
bridge="$HOME/.codex/skills/claude-collab/scripts/bridge.py"
python3 -B "$bridge" cascade --v2 --route standard --mode patch --packet "$packet" --checks "$checks"
```

For design or review, omit patch checks and return text only.
In Plan Mode, use only a verified read-only text command. Create no files.
If that command is unavailable, keep the analysis local and report missing coverage.

```sh
printf '%s' "$packet_json" | python3 -B "$bridge" cascade --v2 --route complex --mode design --read-only --packet -
```

## Check the combined patch before Fable

Use a real build or behavior test that can detect the relevant failure.
A source search can supplement that check. It cannot replace it.
Keep independent final acceptance outside the model request.

**Isolated checks.** If the project test works in the restricted runner, include it in the nonempty `integrated` group.
Use `--project-check integrated`. The bridge runs the group on the combined candidate before Fable.
For example, the following check manifest uses an existing project test in the private source copy.

```json
{
  "support": ["verify.py"],
  "focused": [[["/opt/homebrew/bin/python3.12", "-IB", "verify.py", "focused"]]],
  "integrated": [["/opt/homebrew/bin/python3.12", "-IB", "verify.py", "workflow"]],
  "timeout": 60
}
```

```sh
python3 -B "$bridge" cascade --v2 --route complex --mode patch --packet "$packet" --checks "$checks" --project-check integrated
```

**Local project checks.** If a build needs its own environment or device, declare each required check by name.
Use this path for Gradle, an emulator or another tool that cannot run in the restricted copy.
Do not grant extra permissions to the bridge. Do not mix named checks with `integrated`.

```sh
python3 -B "$bridge" cascade --v2 --route complex --mode patch --packet "$packet" --checks "$checks" --project-check build --project-check journey
```

Without a declared check, a Complex patch requires the external check named `project`.
`PENDING_PROJECT_CHECKS` is a nonzero, resumable stop before Fable. It does not indicate a successful check.

1. Inspect `status.json` and `candidate.diff` in the private artifact directory.
   Verify the base, input hashes, patch hash and allowed paths.
2. Prepare a private copy of that exact project revision and its required local dependencies.
   Check the patch with `git apply --check --whitespace=error`. Apply it only to that copy.
3. Run each declared command. Record its actual exit code, command, revision and output in private evidence.
   Verify the tested files again. Reject modified inputs, skipped checks and incomplete execution.
4. Prepare a private JSON receipt. Copy `candidate_sha256` and `contract_sha256` from the matched checkpoint.
   Include exactly one record per declared name in `checks`.
   Use `name`, integer `exit` and the lowercase SHA-256 of that check's evidence file in `evidence_sha256`.
   Keep evidence files and receipt contents local. Never replace a failed result with a pass.
5. Resume with the same arguments, the checkpoint directory and the receipt.
   A receipt binds Astra's report to the candidate. Astra must verify the actual command, outcome and evidence.

```sh
python3 -B "$bridge" cascade --v2 --route complex --mode patch --packet "$packet" --checks "$checks" --project-check build --project-check journey --resume "$prior" --project-result "$receipt"
```

Submit a repair or a recheck separately from the receipt. Use the resulting checkpoint for the next receipt.
Never repeat a field in a JSON object. If a candidate changes, collect new results.
If an environment failure blocks verification, report the unmet criterion.
Preserve the latest valid checkpoint. Complete independent work while the check is blocked.

## Supply useful failure evidence

For a failed check, have the trusted driver print one short, public example.
Use a single line with a `CASCADE_FEEDBACK ` prefix and three nonempty text fields.

```text
CASCADE_FEEDBACK {"name":"restore-after-restart","expected":"one saved event","observed":"two saved events"}
```

Keep each example within 300 characters. Inspect each field for private content before use.
Never pass raw output, private paths, actual records or secrets. The prefix authorizes disclosure of the example.
The host checks a draft before Opus. Opus corrects confirmed defects in the same response.

## Repair and recheck

- If the checks fail before Fable, keep the blocked candidate. Group related failures by cause.
  For a correction, use `--resume "$prior" --repair "$delta"` against that candidate.
  Keep the original root and packet unchanged. Run the project checks again.
  The first Fable review must cover the entire corrected candidate.
- After Fable, group later material edits against the last covered candidate.
  Use `--resume "$prior" --recheck "$delta"` with the changed files and connected contracts.
  Include each additional contract with `--context path`. Use only previously authorized source paths.
  If you omit explicit context, keep the original read dependencies.
  Never include private test support. If the context is inadequate, stop and supply the missing evidence.
- Keep unchanged completed stages. Never reuse evidence for a different candidate, contract or model.
  For an interrupted request, resume from the latest validated checkpoint with `resumable: true`.
  Preserve the last valid directory if a new attempt fails before it saves the change.
- Treat absent Fable coverage as `PENDING_FABLE`. Never downgrade Complex.
  For repeated failures without new evidence, reconsider the approach. After three failed rounds, revise it.
  Do not initiate a reciprocal review loop.

## Accept the result

Check the compact result first. For each gap, inspect the relevant private evidence.
Follow the [shared recovery and application checks](cascade.md#inspect-evidence-and-recover).
Require `READY_FOR_ASTRA` before acceptance. For Complex, also require matching `fable_sha256` and `candidate_sha256`.
After a Fable correction, repeat every affected check, including external project checks, on the corrected candidate.
A reviewer verdict never clears a failed test. Verify the integrated result independently.
Report the outcome, checks, material limits and evidence location. No operation authorizes a commit, push or release.

For offline regression checks, run `python3 -B scripts/test_cascade_v2.py` and both original suites from the skill directory.
