# Astra-Luna nested Astra experiment

The exact marker `EXPERIMENT: ASTRA_LUNA_NESTED_ASTRA`, supplied only by
`astra-luna-nested-astra.config.toml`, overrides the normal model-aware route's
one-active-child, no-nesting, and no-Astra-from-Astra rules for this opt-in experiment.
It does not change the local or Desktop default. Use native internal subagents
only. Never replace nesting with visible tasks, forks, or nested `codex exec`.

The Astra Medium Standard root plans and owns final acceptance. First it asks
Luna for a read-only capability preflight. Only if nested spawning and child-slot release are available, create a task-specific handoff file in a private temporary directory. Use current-user-only permissions. Include the objective, observable acceptance criteria, exact source references, material constraints, and uncertainties. Exclude secrets, the full conversation, bulk logs, and
unrelated history.

Remove only this generated handoff after acceptance.

The root first starts one fresh `luna_orchestrator_nested` and examines native
nested-spawn and child-slot-release availability with a read-only preflight.
Only after that succeeds
does it start one `astra_watchdog_nested`. The watchdog stays open for the task
but idle: no
timer-based polling, status requests, or duplicate research. Activate it only
with a concrete blocker and evidence.

Luna reads the handoff and coordinates non-overlapping packages. It starts at most one fresh `astra_builder_nested` at a time with `fork_turns="none"` and a self-contained capsule. A builder owns
technical implementation and one focused check, may receive one ordinary repair
while open, and may not spawn.

Luna does not edit production code. The watchdog
diagnoses read-only. It never becomes a concurrent production writer.

At most three spawned threads may be open at once: Luna, the watchdog, and one
builder. Only one agent owns production edits at a time. Luna may spawn only the
builder role. No agent may create a deeper descendant.

Close a builder before
opening another, and close all children after root acceptance. After two builder
packages, the root must reassess remaining criteria and overhead before asking
Luna for another. The root accepts by inspecting the diff and affected contracts
and running proportionate deterministic tests, not by trusting model reports.

First validate a read-only root → Luna → Astra smoke chain. The CLI smoke on 2026-09-17 failed because Luna had no native collaboration interface. The root also lacked a native close operation for child slots. This
profile is not yet validated for substantive work on that runtime. Examine again only
after a relevant runtime update or capability change. `max_depth = 2` is
only a V1 guard, not proof that V2 enforces nesting or that three slots are
available.

If native nesting, a named role, or a required slot is unavailable, stop the experiment. Report the exact limitation. Never report a valid `astra-luna-nested-astra` route or benchmark from a fallback. Record actual
models, reasoning, tiers when telemetry exposes them, parentage, traffic,
latency, acceptance, and repair. Do not infer dollar savings from subscription
quota percentages. Keep the profile opt-in pending paired real-task evidence.
