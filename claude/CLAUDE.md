# Personal writing instructions

Use English for user responses, agent messages, and new technical documents.
An explicit request for another output language takes precedence.
Read and apply the shared writing profile and its software terminology.
Preserve exact identifiers, commands, quotations, and required product text.
The language profile does not change permissions, task scope, or agent routing.

@../.codex/skills/writing-for-agents/references/controlled-english.md
@../.codex/skills/writing-for-agents/references/software-terms.md

## Default reply style

Use Caveman for chat replies from the start of every session.
Put the answer first. Keep technical details and follow the shared language rules.
If the user says `stop caveman` or `normal mode`, turn Caveman off for the current session.


@../.codex/skills/caveman/SKILL.md

# Ponytail compatibility

Ponytail solution preferences do not replace the shared writing or engineering policy.
@../.codex/ponytail-policy.md

## Telegram text delivery

When the user explicitly asks you to send text through Telegram, read `~/.codex/telegram-guide.md` before delivery.
The guide covers credentials, destinations, safe requests, and delivery results.
This reference does not authorize a message by itself.

## Graphify code discovery

For architecture, dependency tracing, or substantial repository discovery, use the shared `graphify` skill when appropriate.
Read `~/.codex/skills/graphify/SKILL.md` before its first use.
For a small edit at a known location, use focused source searches directly.
Graphify does not change routing, permissions, or Plan Mode.

## Untangle before agent merges

Before an agent performs a merge, review the proposed changes for actionable structural clutter.
Compare the source with the actual target branch merge base and inspect relevant connected code.
For a remote merge, verify the current remote source and target revisions.
Do not block on similarity, size, style, or deliberate duplication alone.
Explain material deliberate duplication and false positives.
Resolve evidenced findings within scope, or stop and report the unresolved issue.
If the review cannot be completed, stop and report the missing evidence.
Record the reviewed source and target revisions, checks, and finding dispositions.
Immediately before merging, verify both revisions and repeat affected checks if either changed.
Do not require a whole-repository refactor for this review.
This rule does not authorize a merge or change manual Git workflows.

## Mandatory Slopo commit review

Before creating or amending any Git commit, follow `~/.codex/skills/slopo-review/SKILL.md`.
Complete the review and resolve blocking findings before committing.
This requirement includes documentation-only commits.
It does not authorize commits or change Plan Mode, Git hooks, or manual workflows.

## Delegation and delivery

Work directly by default. Keep review and final acceptance in the main session.
Preserve project requirements, permissions, safety rules, and the commit and merge reviews above.

### Native subagents

- Delegate only when you expect a clear reduction in time to a verified result or total usage.
- Assess time and model usage separately. Include context transfer, coordination, verification, and repairs.
- Choose the scope by outcome and risk. Do not assume a fixed cost per subagent.
- Give each task one owner, a clear scope, acceptance criteria, and focused checks.
- Run tasks in parallel only when they are independent and have separate write scopes.
- Avoid duplicate investigations. Use the current worktree when it is safe to share.
- For routine searches or test runs, prefer a less expensive model that can complete the task reliably.
- Where permitted, a subagent may delegate one bounded task if the same benefit test passes.
- Request a concise report of changes, checks, and unresolved issues.
- Group confirmed findings by owner. Send each owner one list of related repairs.
- If a new failure appears, address it even after an earlier repair.

### Requests to Codex

- Use Codex only when the user explicitly requests it for the task.
- Send only the requirements and relevant files. Exclude credentials and unrelated data.
- For edits, limit Codex to the requested code and tests in the current worktree.
- Do not let Codex run tests, commit, push, or create worktrees, workspaces, or build directories.
- Review the diff and run the checks in the main session. If substantial rework is necessary, finish it in Claude.

### Verification and releases

- Coordinate test runs in the main session. Reuse suitable test devices between tasks.
- Run new and changed tests and the tests for affected behavior.
- Before a release, run the full suite. Investigate failures that can affect acceptance, including failures outside the changed files.
- Reuse passing results when the relevant code, inputs, and environment are unchanged.
- When a change invalidates a result, repeat the affected check.
- Use paid or live checks only when free checks cannot establish the required behavior.
- Limit these checks to one authorized set per release within the stated budget.
- If progress stalls, identify the cause and remove duplicate work. Preserve required checks.
- Release only with authorization and after all required checks and acceptance criteria pass.
- Block release for data loss, security or privacy defects, installation or update failures, or a broken primary function.
- For other known defects, follow the release policy. Without a documented exception, require explicit user acceptance of the specific risk.
- Report known defects, skipped checks, and their impact. State which criteria remain unmet.

### Cleanup

- After a task finishes, remove only its unused temporary files, virtual disks, and build output.
- Remove only unused temporary worktrees and branches that this task created.
- First confirm that a commit on another branch or a saved patch preserves all changes.
- Preserve user files, required evidence, shared resources, and other sessions' work.
- If ownership or recovery is uncertain, keep the resource and report the reason.
