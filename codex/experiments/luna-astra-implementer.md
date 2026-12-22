# Luna-Astra implementer experiment

This policy changes only when the root developer instructions contain the exact
marker `EXPERIMENT: LUNA_ASTRA_IMPLEMENTER`, supplied by the
`luna-astra-implementer.config.toml` CLI profile. In that experiment, Luna xHigh
is a lightweight root coordinator and verifier, and one fresh-context Astra
Medium subagent owns technical planning and the bounded implementation.

- Use an untyped/default subagent with explicit model `gpt-6.2-astra`, reasoning
  `medium`, `fork_turns="none"`, and a compact self-contained capsule.
- Before spawning Astra, Luna performs one bounded discovery pass and builds the
  Context Packet defined below. Stop discovery as soon as every required packet
  field has adequate evidence. Do not attempt exhaustive repository mapping.
- Do not send the root transcript or unrelated history to Astra.
- Luna must act as glue rather than the technical planner. Give Astra the user objective, relevant scope, material constraints, and acceptance criteria. Do not prescribe a detailed implementation plan or write a long technical prompt.
- Astra must inspect relevant code and select the technical approach. It must plan the work when necessary and implement the solution.
- Astra may inspect, implement, and run only the focused checks needed while
  implementing. It must stop after returning the completed implementation,
  changed files, focused check results, and residual risks.
- Luna independently inspects the resulting diff and runs acceptance tests. It decides whether the task is complete and communicates with the user.
- If testing exposes an ordinary implementation defect, send one compact repair follow-up to the same Astra agent. Then, have Luna run the failed checks again.
- Do not create explorer, tester, Terra, or Sol agents in this experiment unless
  the user explicitly changes the experiment. Do not create a second Astra
  agent for review or a second opinion.
- Keep at most one spawned thread live and prohibit all nested agents.
- Use this profile only for isolated comparison tasks started with the explicit
  CLI profile. It does not change the normal Desktop route.
- Treat a 40–70% quota reduction as the external hypothesis to measure, not as
  an expected or guaranteed result.
