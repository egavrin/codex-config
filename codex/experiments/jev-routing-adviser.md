# Jev routing-adviser shadow experiment

The exact marker `EXPERIMENT: JEV_ROUTING_ADVISER` selects an opt-in shadow
experiment, not a new default route. It applies to a Terra root. Jev is a
decision adviser, never a planner or implementer. Gather one bounded Context
Packet and manually reduce it to a JSON packet containing only `objective`,
`acceptance_criteria`, `constraints`, and `complexity_signals`. Exclude source
code, raw logs, private identifiers, secrets, and the root transcript. The
allowlist and pattern checks in `~/.codex/jev_router.py` are a safety backstop,
not a guarantee that every secret is detected.

Run `preview` and show the complete `state_to_send` and SHA-256 to the user.
The root may run `query` only after the user explicitly approves that exact preview. Use the preview digest and existing `TYPESAFE_API_KEY`. Follow API Keys and Local Environment above (preserve a non-empty environment value, otherwise load it from `~/.env`). Fresh key rotation is not required before
each request. Never paste a key into a command, prompt, file, or report.

If
approval, key, or API access is missing, skip the call and continue the normal
Terra route. For a changed packet, obtain approval for a new preview.

One Jev API request contains three independent choices: `planning` (`none` or
a model/reasoning pair), `implementation_without_plan`, and
`implementation_with_plan`. The client combines them into two recommendations:
whether to use a separate planner (and its pair), then the implementation pair
from the branch matching that planning choice. The unused implementation branch
is retained for audit, not acted on. Some proposed pairs have no installed named role and remain advisory candidates.

Do not infer runtime dispatch support from a Jev response. The pilot confidence floor is 0.7 for planning and the selected implementation branch. Uncertainty in the unused branch does not invalidate the composed recommendation. Do not invent a joint probability.

In all cases,
the actual dispatch remains the default model-aware route: Terra Direct or
Terra-to-Sol with only evidence-gated Astra escalation. Do not spawn an Astra planner merely because Jev recommends one. Never bypass the Sol gate, add a tester, or exceed one active child. Record both Jev stage suggestions and the actual route. Also record disagreements, response latency, token usage, acceptance, and model traffic for later comparison. The root still owns acceptance.
