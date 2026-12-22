---
name: claude-collab
description: "Run an authorized Claude Code cascade or request a manual Sonnet, Opus or Fable review or patch. Codex owns final acceptance."
---

# Claude Collab

## Automatic route

Only the effective Codex root can start an automatic cascade under `PROFILE: ASTRA_CASCADE`.
For new work under Cascade v2, read the [v2 procedure](references/cascade-v2.md). Use `bridge.py cascade --v2`.
For an active v1 operation, keep the [original procedure](references/cascade.md) and its command without `--v2`.
Use the required stages in order. Never run a native child and Claude concurrently on the same task.
A reviewer corrects confirmed defects in its own response. The host validates each change on an isolated copy.
Mark missing final Fable coverage as `PENDING_FABLE`. Use `--resume` only with unchanged inputs.
In Plan Mode, use only the verified `--read-only` text procedure. Do not use the manual commands that save artifacts.
Follow permissions, explicit route overrides and named experiments. Never send local-only content.
The root reviews and applies changes, runs acceptance checks and decides completion.

## Manual route

Use the manual commands below for explicit Claude requests or `$claude-collab`.
Automatic skill selection remains disabled with `allow_implicit_invocation: false`.
The global instructions authorize the automatic command separately. Available quota alone never authorizes a request.
Select the requested family with High effort. Use `opus` by default. Also support `sonnet` and `fable`.
Never substitute another model after a failure. Report the requested family and observed model IDs.
Report the manual external route as `<effective-root>-claude`, separately from the root model, reasoning and observable service tier.
The restricted CLI runs outside the native agent list. Astra can remain in Persistent mode.
If the request fails, preserve evidence and report the reason. Continue authorized work when the user's route permits it.

No fixed request or retry count applies.
Use further calls for a concrete task need, including review after fixes.
Send only current source, affected findings and changed evidence. Resolve a stale baseline before proposing a new change.
Never force a conflicting patch. Do not retry while the blocker persists. The helper does not retry automatically.
Avoid reciprocal review loops. Never invoke the bridge recursively or run a native child on the same task concurrently.

## Prepare and invoke

Read [the packet and command reference](references/bridge.md) before the first
request. Use the standard-library helper at `scripts/bridge.py`. It exposes
`doctor`, `sync-skills`, `preflight`, `run`, and `cascade`.
For the two manual packet actions, pass `--model opus|sonnet|fable --mode review|patch --packet FILE`.
If multiple CLI installations exist, select the verified executable with `--claude-bin` before the action.

Before each manual request, run `preflight` with the same model, mode, and packet. Preflight does
the complete bundle validation of `run`, but it calls no CLI and synchronizes no
skills. If preflight fails, correct the packet locally. Use the reported field and
index in `diagnostic`, `failure_reason`, and the section sizes in `packet_size`.
Typical causes are an incorrect path, a missing Ponytail level, and an oversized
bundle. `run` validates the current inputs again before the model request.

Keep the mandatory policies and the scope. If the bundle is too large, divide the
work into coherent packages. Do not remove required context. While Claude works,
do not edit the scope files. Independent root work may use other paths. The input
packet keeps its nine fields, and the response keeps `explanation` and `diff`.

Select relevant skills and required related documents yourself. The helper bundles
each selected skill's complete `SKILL.md`, linked local documents, and explicitly
selected references. It also reads scoped source files and project instruction
files. Claude may report missing material. It cannot fetch more context. Examine
the packet for unnecessary sensitive information before sending it.

Do not include
credentials, a full conversation, bulk logs, or unrelated private material. The
helper's sensitive-content check is a backstop, not a perfect detector.

Use only the existing `claude.ai` subscription login. This workflow is an explicit exception to generic API-key loading. Never read `~/.env`, credential files, or secret values. Never add API fallback, modify authentication, change billing, or enable Extra Usage. The helper examines authentication in the same sanitized child
environment used for the request and fails closed unless it reports `claude.ai`
and `firstParty`. Subscription selection cannot turn off account overages already
enabled by the user.

Reported cost estimates are not subscription charges.

Each restricted request uses the selected model, `--effort high`, no tools, and one fresh turn without session persistence. Stream events supervise progress. The
default watchdog stops after 15 minutes without meaningful model progress. Healthy
progress has no default total wall-clock cap. An explicit optional total budget
can bound a package. The helper emits sanitized progress every 30 seconds and writes it to private `progress.json`.

Nonempty text or thinking deltas and a first completed assistant message count as model progress.
Strictly increasing positive thinking-token estimates also count after a `message_start` for the requested family.
Status records `cli_version` and, on failure, the
fixed codes `failure_stage` and `failure_reason`. Use these codes to select a repair or the fallback.

While you supervise a request, send meaningful status to the user within 60 seconds. Heartbeats prove helper liveness only and
do not renew inactivity. Never infer oversized context from a wall timeout alone. Safe/restricted mode
suppresses custom hooks, MCP, installed plugins, skills, and ambient instructions for that
invocation.

The helper disables four additional built-ins only in its child processes. It rejects unexpected plugins, tools, and MCP servers.
It supplies shared skills in the packet. Ordinary Claude sessions keep their own settings.

If the user needs a Claude `Agent` with tools, read [the MCP limits](references/bridge.md#claude-code-mcp-agents).
Never drop `--restricted` from the bridge or switch to MCP after a failure.
**When Claude receives this skill as context, do not invoke the bridge recursively.**

## Accept the result

Review the private artifact paths printed by the helper. A successful patch result
means that path, baseline, and `git apply --check` validation passed on the proposed change. Nothing has
been applied. Read the explanation and diff.

Make sure that the scope and behavior match the task. Immediately before application, compare the recorded baselines with the current files. From the recorded project root, run `git apply --check`, then `git apply`.

Do not
force stale or conflicting patches. Review the resulting diff and run proportionate
project checks. Keep provider limitations distinct from product defects.

For reviews, inspect whether findings cite the supplied evidence and answer the
acceptance criteria. Missing context is a finding, not permission to inspect more
files. Completion is conditional on Codex acceptance, the relevant checks, and disclosure
of unresolved criteria and material risk.

## Shared library

`sync-skills` creates per-directory symlinks from `~/.claude/skills` to visible
user skills under `~/.codex/skills`. Run it after installing new user skills. `run` and writable `cascade` operations also sync before sending a request. It includes installed user directory aliases, excludes hidden/system entries and
plugin-cache roots, and preserves independent entries.

Bundled sibling references
may resolve only to approved visible user skill roots. Nested symlinks remain
rejected. Only exact links recorded in its ownership manifest
can be removed as stale. Resolve reported conflicts explicitly without overwriting
user entries.

Codex invokes `$skill-name`. Ordinary Claude uses `/skill-name`.
Use a separate native session's local `/skills` listing to examine native discovery. Bridge safe mode intentionally disables discovery for that request.

## Shared language policy

Every request includes the full controlled English profile, rule map, and software term list from `writing-for-agents`.
The helper adds `communication_policy` to the generated bundle. The input packet schema stays unchanged.
If a policy document is absent, the helper stops before the model request.
The complete encoded bundle, including this policy, must fit within the existing 256 KiB limit.
The policy changes prose only.

It adds no permission or scope.


## Ponytail plugin context

The installed Ponytail plugin supplies instructions in ordinary Codex and Claude sessions.
The restricted companion does not execute its hooks or scripts.
Read [the source registry](references/ponytail-source.json) for its pinned identity.
Select applicable plugin instructions through the existing skills array.

Use the plain names ponytail, ponytail-review, ponytail-audit, ponytail-debt, ponytail-gain, or ponytail-help.
The helper reads only registered, hashed documents from the pinned checkout.
It keeps this catalogue separate from shared user-skill synchronization.
A selected name that also exists as a user skill causes a conflict.
Resolve that conflict without replacing user files.

For an active core mode, select ponytail and state its level on a separate objective line:
Ponytail level: full
Use lite or ultra when that is the active level.
With off, omit the core skill.
If the current level is unknown, report that gap and omit the core skill.

Select a one-shot skill only for the applicable requested task.
Review, audit, debt, gain, and help remain independent of the core mode.
The helper includes ~/.codex/ponytail-policy.md with selected plugin material.
Missing policy, source changes, or unregistered instruction references stop the request.
README and benchmark navigation links authorize no additional reads.
All included text counts toward the existing 256 KiB limit.

Ponytail preferences do not change scope, Plan Mode, tools, authentication, routing, supervision, or acceptance.
