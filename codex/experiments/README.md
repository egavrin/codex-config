# Experimental profiles

For a named experiment, match the exact marker in the active root developer instructions to one row.
Read only the linked policy for that row. Apply the shared rules below when the selected profile permits the role.
Use each profile's own limits and dispatch order. Preserve unrelated global requirements.
For a missing or ambiguous match, report the selection problem. Do not silently substitute another route.
An explicit role request alone does not activate a profile. For such a request, consult only the applicable role rules.

| Root marker | Policy |
| --- | --- |
| `EXPERIMENT: JEV_ROUTING_ADVISER` | [Jev routing-adviser shadow experiment](jev-routing-adviser.md) |
| `EXPERIMENT: TERRA_ASTRA_PLAN_BUILD` | [Terra-Astra plan/build experiment](terra-astra-plan-build.md) |
| `EXPERIMENT: ASTRA_LUNA_NESTED_ASTRA` | [Astra-Luna nested Astra experiment](astra-luna-nested-astra.md) |
| `EXPERIMENT: ASTRA_SOL_RESEARCH` | [Astra-Sol research profile](astra-sol-research.md) |
| `PROFILE: ASTRA_TERRA_STANDARD` | [Astra-Terra Standard comparison profile](astra-terra-standard.md) |
| `EXPERIMENT: TERRA_LUNA_SOL_ASTRA` | [Terra-Luna-Sol-Astra experiment](terra-luna-sol-astra.md) |
| `EXPERIMENT: LUNA_TERRA_CONTEXT_SOL_ASTRA` | [Luna-Terra-context-Sol-Astra experiment](luna-terra-context-sol-astra.md) |
| `EXPERIMENT: LUNA_ASTRA_IMPLEMENTER` | [Luna-Astra implementer experiment](luna-astra-implementer.md) |
| `EXPERIMENT: LUNA_SOL_ASTRA_ESCALATION` | [Luna-Sol-Astra escalation experiment](luna-sol-astra-escalation.md) |

These files contain instructions only. The corresponding `*.config.toml` selects each profile.
The public snapshot omits the local launch settings for Jev, Terra-Astra plan/build and Astra-Luna nested Astra.

## Additional role settings

Apply the global runtime routing contract. These settings grant no authority to assign a role.

| Role | Model | Reasoning | Service tier |
|------|-------|-----------|--------------|
| `astra_executor_standard` | `gpt-6.2-astra` | `medium` | `default` |
| `astra_executor_high` | `gpt-6.2-astra` | `high` | `default` |
| `astra_executor_xhigh` | `gpt-6.2-astra` | `xhigh` | `default` |
| `astra_planner_standard` | `gpt-6.2-astra` | `medium` | `default` |
| `astra_builder_standard` | `gpt-6.2-astra` | `medium` | `default` |
| `luna_orchestrator_nested` | `gpt-5.6-luna` | `medium` | `default` |
| `astra_builder_nested` | `gpt-6.2-astra` | `medium` | `default` |
| `astra_watchdog_nested` | `gpt-6.2-astra` | `medium` | `default` |
| `terra_context_compactor_fast` | `gpt-5.6-terra` | `medium` | `fast` |
| `tester` | `gpt-5.6-luna` | `high` | inherited |
| `senior_executor` | `gpt-6.2-sol` | `medium` | inherited |
| `luna_evidence_collector_fast` | `gpt-5.6-luna` | `medium` | `fast` |
| `luna_light_worker_fast` | `gpt-5.6-luna` | `medium` | `fast` |
| `luna_acceptance_verifier_fast` | `gpt-5.6-luna` | `medium` | `fast` |

## Context and acceptance

Use the **Context Packet contract** and **Context Transfer** in the global [AGENTS.md](../AGENTS.md).
In the Terra-Luna-Sol-Astra experiment, Luna collects evidence and Terra compacts the packet.
In that experiment, the Luna acceptance verifier owns the acceptance suite and reports its evidence to Terra.
Use experimental Astra delta capsules only when the named experiment permits them.
Named experiments that use `senior_executor_standard` retain their Worker capsule and `Research Slot: withheld` requirements.

When a named experiment permits Astra escalation, the root sends Astra a delta packet. Include the unresolved acceptance criterion, relevant original packet facts, and Sol's concrete evidence. Include current changed paths and the smallest remaining ownership surface. Do not resend completed work or the original
packet wholesale.

## Sol research-slot policy

This policy applies whenever a selected `senior_executor` receives a Sol package,
in an explicit profile that permits this role and nested research.
The normal `sol_implementer_high` role never receives a Research Slot. A Research Slot is
**withheld by default**. A senior-executor capsule must explicitly say `Research
Slot: withheld` or `Research Slot: granted`. Only the latter gives permission for one Luna
Medium read-only investigator.

Before the slot grant, Astra must make sure that capacity is available within the cap of two live spawned threads. This count must include the prospective nested investigator. Astra must terminate or release its own researcher and reserve the freed slot exclusively for Sol.
Astra must not use a reserved slot. The Luna investigator may not spawn agents,
and neither Sol nor the investigator may delegate any further work. Sol must
terminate or release the investigator before Sol reports its package complete.

If the slot or native delegation is unavailable or the slot is withheld, Sol reads directly. It must not use `codex exec` or another nested-Codex workaround.
Sol owns ordinary repair in its package. The root owns contracts and starts
testing after Sol reports completion.

## Senior Executor Escalation Gate

This gate applies to the optional `senior_executor` role in profiles that expose
it. It does not apply to normal `sol_implementer_high` delegation or a named experiment's primary `senior_executor_standard`. For the optional role, use at most one senior executor at a time. At least one condition below must hold:

- one focused Terra worker attempt produced concrete evidence that the bounded
  package exceeds Terra's reasoning capability.
- The package is a high-uncertainty or difficult cross-component diagnosis. The capsule explains why Sol should investigate first. A failed Terra attempt is not required.
- The package is intrinsically difficult mathematical, algorithmic, logical, architectural, or cross-cutting work. The root can explain why Terra is unlikely to be reliable.
- A material architecture or contract decision has one hard remaining implementation package. Stronger reasoning is necessary for that package.

Do not escalate merely because a task is large or a worker still runs. An ordinary first-result repair or possible Sol speed improvement is also insufficient. Record the
qualifying evidence in the Senior Executor capsule. Give it non-overlapping
ownership, one focused attempt, and proportionate validation.

It must not spawn
subagents except for the explicitly granted Research Slot under the shared Sol
research-slot policy. If it cannot complete the package, return the decision to
the root. Do not create a chain of senior agents.

The active research profile's
Sol-primary rule supersedes this base-route gate.

## Role instructions

### Tester capsule

- `Task ID`
- `Verification Context`
- `Verification Goal`
- `Acceptance Criteria and Risks`
- `Main-Agent Guidance`

The tester independently chooses proportionate checks, reports observable
evidence, and distinguishes product failures from environment limitations. The
tester must not repair production code.

### Senior Executor capsule

Use the Worker capsule structure, but explicitly add:

- `Escalation Evidence`, stating why Sol was selected, including why it should
  investigate first when Terra has not run.
- `Experiment Marker`, repeating `EXPERIMENT: ASTRA_SOL_RESEARCH` when active
  or stating `none` otherwise, and
- `Research Slot`, explicitly `granted` or `withheld` (withheld by default).

The senior executor receives one bounded hard package, not the complete project
or an open-ended request.

## Experimental ownership and checks

The remaining ownership guidance applies only to experimental profiles that
give permission for replacement workers or testers.

- The assigned worker owns its package through ordinary implementation,
  self-check, focused repair, and revalidation.
- In experimental profiles with a tester, return an ordinary defect to the same worker with focused evidence. If independent rechecking is warranted, send the repair delta to the same tester.
- After one evidence-free or materially incomplete worker response, send one
  focused retry with the missing evidence or criterion.
- After a second focused failure, replace the worker, narrow the package, or
  escalate the decision. Do not enter an unbounded repair loop.
- Escalate to the root only for architecture or contract changes, conflicting packages, expanded ownership, or security or migration risk. Escalation is also permitted for ambiguous causal evidence or an external blocker.
- The root may make the required decision and issue a revised capsule. It should not take over routine production merely because a worker needed repair.

These tester rules apply only to explicit experimental
profiles where those roles are permitted. Do not start a tester while the implementation
it must test is still running. Wait for the relevant worker to finish, then
give the tester the completed state and acceptance criteria. A tester must not
poll, wait for, coordinate, or inspect the status of sibling agents.

The remaining tester guidance applies only to explicit profiles where it is permitted.

- Small reversible changes may rely on focused worker validation.
- Use `tester` for substantive behavior changes, regressions, important boundary
  cases, cross-component changes, or when independence materially improves trust.
- Do not create a separate tester for routine, low-risk, or easily reversible changes when deterministic worker checks already cover acceptance.
- A justified verification cycle may include explorer, worker, tester, and repair by the same worker. That same tester may perform a focused recheck. Preserve that cycle
  when the risk warrants it. Remove only duplicate or evidence-free passes.
