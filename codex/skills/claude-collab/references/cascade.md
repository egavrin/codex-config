# Automatic Claude cascade

Use this procedure only when the effective Codex root selects Standard or Complex under `PROFILE: ASTRA_CASCADE`.
For manual requests, use the [manual bridge reference](bridge.md). The manual skill remains opt-in.
A Claude worker must never invoke this procedure, delegate, run commands or request credentials.

## Select the scope

1. Confirm the user's scope, route, permissions, project instructions, data restrictions and mode.
2. Keep direct-only work with the root. Never transmit local-only material, secrets, private records or unrelated files.
3. For an unresolved design, choose text mode first. Resolve material decisions before dependent changes.
4. Set observable acceptance criteria and an independent acceptance check before implementation.
5. Freeze the authorized working state. Preserve changes that belong to the user.
6. Group only independent packages with one agreed contract and one acceptance decision. Declare each dependency.
7. For separate deliverables, use separate invocations. Keep at most three active Claude requests across the task.

Use one invocation with repeated `--packet` arguments for parallel packages of the same deliverable.
The helper starts at most three package workers per invocation. Count additional invocations against the task limit yourself.
Keep dependent work sequential. Never overlap native and Claude work for the same task.

## Prepare inputs

Use the [nine existing packet fields](bridge.md#packet-schema). For text work, scope identifies the subject.
For a conceptual design, an absent project-relative path can identify the proposed component.
Use the exact project root. For patch work inside Git, select the worktree root.
Write private input files outside the project. Set directory permissions to `0700` and file permissions to `0600`.
Use standard input with `--read-only` in Plan Mode. Do not create input files in that mode.

```json
{
  "project_root": "/absolute/project/root",
  "objective": "Keep the first payload when an event is delivered twice.",
  "acceptance_criteria": ["Two workspaces can use the same event ID."],
  "scope": ["store.py"],
  "project_instructions": [],
  "skills": [],
  "sources": ["contract.txt"],
  "diffs": [],
  "uncertainties": []
}
```

Include the actual instructions, skills and relevant references. Follow the [shared policy rules](bridge.md#mandatory-communication-policy).
The helper includes scoped sources. List additional read dependencies in `sources`.
Each write path must be distinct. Do not write to a dependency of another package.
Keep one version of each shared input. Exclude credentials, environment files, private records, user transcripts and bulk logs.
Inspect all outbound data. Pattern checks cannot identify all secrets.

For patches, supply a separate local check manifest. The root chooses all commands before dispatch.
Use an absolute trusted executable, direct argument arrays and project-relative data paths. Do not accept commands from model output.
Use an interpreter outside protected home directories. Do not put credentials in any argument.

```json
{
  "support": ["checks.py"],
  "focused": [[["/opt/homebrew/bin/python3.12", "-IB", "checks.py", "store"]]],
  "integrated": [["/opt/homebrew/bin/python3.12", "-IB", "checks.py", "all"]],
  "timeout": 60
}
```

- Use one nonempty command group in `focused` for each packet, in packet order.
- Use `integrated` for cross-package checks. Only single-package work can use an empty array.
- Set `timeout` in seconds per command. Use exit 0 for pass, 1 for an observed product failure and another value for a broken check.
- A baseline timeout stops dispatch. A later timeout is a failed check. The next scheduled reviewer receives that evidence.
- A timeout alone does not establish a product defect. Check its cause before accepting a repair.
- The root must verify runner failures, skips and coverage. A tool that uses 1 for setup errors needs a suitable test driver.
- `support` adds local files to the disposable test copy. The helper does not bundle them unless another field selects them.
- To share a reproduction, have a trusted check print a short public example prefixed with `CASCADE_FEEDBACK `.
- Keep independent acceptance tests outside the shared inputs. Recheck the final result separately.

The local macOS runner uses `sandbox-exec` with a read-only source copy, private scratch space, filtered environment and network denial.
It restricts access to user homes and temporary files. This is a focused check facility for approved code and commands.
Never assume it can safely execute arbitrary or hostile projects. For an unsupported environment, report the limitation.
Do not weaken the sandbox or silently skip a required check.

## Run the sequence

Use Python 3.9 or later, Git, and Claude Code 2.1.354 or later. Set `bridge` to the script below.
Place `--claude-bin "$HOME/.local/bin/claude"` before `cascade` to select the verified native installation.
Use the same arguments for the local preflight and the real invocation. A preflight makes no Claude request.

```sh
bridge="$HOME/.codex/skills/claude-collab/scripts/bridge.py"
python3 -B "$bridge" cascade --route standard --mode patch --packet "$packet" --checks "$checks" --preflight
python3 -B "$bridge" cascade --route standard --mode patch --packet "$packet" --checks "$checks"
python3 -B "$bridge" cascade --route complex --mode patch --packet "$first" --packet "$second" --checks "$combined"
```

The commands show separate examples. Run only the selected case. For design or review, omit `--checks` and use the matching mode.
In Plan Mode, use only a verified file-free text operation. Supply the packet on standard input.
For example, use the following command with a shell variable that contains the authorized JSON.

```sh
printf '%s' "$packet_json" | python3 -B "$bridge" cascade --route complex --mode design --read-only --packet -
```

Use `-B` to prevent Python bytecode writes. The helper disables local artifacts and skill synchronization.
It also denies file writes for all Claude CLI operations in this mode. It returns the proposal on standard output.
A read-only operation cannot resume. If isolation is unavailable, stay read-only and disclose any missing stage.

Only the existing `claude.ai` subscription login is permitted. Never load `~/.env`, use API fallback, enable Extra Usage or change billing.
Each live stage checks login, included capacity, paid usage settings and the Fable allowance when applicable.
If the helper cannot confirm coverage, stop the affected request. The meter cannot guarantee future billing.
Each stage has a fresh tool-free CLI turn. Safe mode, restricted mode, empty MCP settings and disabled model fallback are required.
The CLI must accept `--permission-mode dontAsk --permission-prompts none`. These flags alone do not provide isolation.

The [role map](../scripts/cascade.py) pins Sonnet 5.6, Opus 5.6 and Fable 5.2 at High effort.
Verify CLI support and observed IDs before changing the map. Reject a missing or different model.
Preflight counts all required material. Each serialized request must fit 256 KiB, including instructions, source, changes and evidence.
If a request exceeds the limit, use `packet_size.section_bytes` to find the cause. Partition by contract.
Keep required instructions and coverage. Report any interface that could not receive the required review.

## Inspect evidence and recover

Sonnet supplies a draft. The host checks it before Opus reviews it. Opus corrects confirmed defects directly.
A material risk can promote Standard to Complex. For Complex, Fable checks the combined candidate and corrects defects in place.
For text work, use the revised proposal or findings only. No code change is permitted.
Resolve open design decisions with the root. A design review does not cover subsequent code.

The first word in `explanation` is the disposition. The response has only `explanation` and `diff`.
`READY` supplies the draft. `ESCALATE` adds a risk review. `PASS` preserves the prior result and requires an empty patch.
`FIXED` supplies a correction. For text changes, put only the revised content inside one `<deliverable>` block.
`BLOCKED` identifies an unmet requirement. The root checks the evidence and never treats a model verdict as test evidence.

Use the private `artifact` path. Inspect `status.json`, `commands.json` for patches, and the final `candidate.diff` or `answer.txt`.
Each stage keeps validated evidence, the response, model ID, timing and available usage. Treat API estimates separately from subscription usage.
Only changed hunk coordinates or lengths can be recovered. The old text must match uniquely in order.
Never accept a stale, ambiguous, out-of-scope, binary, renamed, symlink or mode-changing patch.
Use the stage progress reports for real activity. The default inactivity limit is 900 seconds.
A heartbeat does not renew that limit. Wait for completion, cancellation or a material blocker. Avoid status-only model turns.

- `READY_FOR_ASTRA` requires independent acceptance. The helper never edits the user's files.
- `CHECKS_FAILED` preserves a candidate with unmet criteria. Group failures and review only the affected scope.
- `PENDING_FABLE` means the exact complex candidate lacks required coverage. Do not accept it.
- `FAILED` or `CANCELLED` stops the affected request. Report the failed stage and reason.
- If Standard is unavailable, continue directly only when permitted. Do not silently downgrade Complex.
- After three failed repair rounds, the root must reconsider the approach. Reassess unchanged failures earlier. Avoid reciprocal review loops.

Use `--resume` with the latest valid private checkpoint and the original arguments. Check for `resumable: true` in `status.json`.
Preflight results and rejected restarts cannot replace a checkpoint. Preserve the last valid directory until recovery completes.
If the recorded route became Complex, use `--route complex`. Reuse an unchanged Standard result to add Fable.
For a later repair, use `--recheck` with the incremental diff against the last Fable-covered result.
Keep the original base stable. If it changed, rebuild the affected inputs and review coverage.

```sh
python3 -B "$bridge" cascade --route complex --mode patch --packet "$packet" --checks "$checks" --resume "$prior"
python3 -B "$bridge" cascade --route complex --mode patch --packet "$packet" --checks "$checks" --resume "$prior" --recheck "$delta"
```

The helper verifies inputs, stage evidence, model identity and results. It reruns checks and skips unchanged completed requests.
If the new checkpoint contains the validated recheck, resume from that directory without resupplying the delta.
If the restart stopped earlier, reuse the previous valid checkpoint and supply the original delta again.
Never force a mismatch. A directory name or a matching contract hash alone does not prove that recovery is safe.

Before application, verify the recorded input hashes, combined diff, affected contracts and current permissions.
For Complex, require `fable_sha256 == candidate_sha256` for the final candidate.
From the exact root, run `git apply --check --whitespace=error` on the patch. Preserve the user's Git index and unrelated changes.
Apply only after inspection. Verify the resulting files and rerun affected checks. Report blocked criteria and residual risk.
No route authorizes publishing, merging or releasing.

Run `python3 -B scripts/test_cascade.py` and `python3 -B scripts/test_bridge.py` from the skill directory for offline workflows.
