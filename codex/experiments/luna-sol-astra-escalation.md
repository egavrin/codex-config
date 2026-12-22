# Luna-Sol-Astra escalation experiment

This policy changes only when the root developer instructions contain the exact
marker `EXPERIMENT: LUNA_SOL_ASTRA_ESCALATION`, supplied by the
`luna-sol-astra-escalation.config.toml` CLI profile. In that experiment, Luna xHigh coordinates and tests work. One fresh-context Sol Medium subagent owns primary technical planning and implementation. Astra Medium is available only for a narrow unresolved package after escalation with supporting evidence.

- Before spawning Sol, Luna performs one bounded discovery pass and builds the
  Context Packet defined below. Stop discovery as soon as every required packet
  field has adequate evidence. Do not attempt exhaustive repository mapping.
- Give Sol the compact self-contained Context Packet. Use explicit model
  `gpt-6.2-sol`, reasoning `medium`, and `fork_turns="none"`.
- Luna must not prescribe a detailed technical approach. Sol owns inspection,
  technical planning, implementation, and focused implementation checks.
- If Sol can complete the package, it must do so and Astra must not be called.
- Sol may request Astra escalation only after a focused attempt produces a concrete blocker or isolates an intrinsically difficult remainder. Its report must identify the unresolved acceptance criterion, evidence from the attempt, and smallest remaining ownership surface. It must explain why Astra is necessary.
- Sol must finish before escalation. Luna evaluates the evidence and, only when
  justified, starts one fresh-context Astra Medium agent for the unresolved
  package. Sol must never spawn Astra or any other agent itself.
- Give Astra only the original objective necessary to understand the remainder, relevant constraints, precise unresolved package, and compact Sol evidence. Do not transfer either full thread or ask Astra to repeat completed
  Sol work.
- Luna independently inspects the combined diff and runs acceptance tests. Send at most one focused repair follow-up to the agent that owns the defect. Then, have Luna repeat the failed checks.
- Keep at most one spawned thread live. Prohibit nested agents. Create no explorer, tester, Terra, or second-opinion agents unless the user explicitly changes the experiment.
- Use this profile only for isolated fresh-task comparisons. Record how often
  Astra escalation occurs. Avoiding unnecessary Astra calls is a primary success
  criterion.
