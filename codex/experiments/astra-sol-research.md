# Astra-Sol research profile

This policy changes only when the root developer instructions contain the exact
marker `EXPERIMENT: ASTRA_SOL_RESEARCH`, supplied by the
`astra-sol-research.config.toml` CLI profile. In that experiment, Astra Extra
High is the root and Sol Medium is the default primary subagent for substantial
coding and difficult diagnosis. Terra is used only when the task capsule
explicitly assigns Terra. While the profile is active, this marker takes precedence over the default model-aware route. It does not replace unrelated routing, verification, safety, or completion instructions.

`agents.max_depth` is a V1 guard only. Multi-agent V2 currently does not enforce
it, so these explicit capsule and slot rules are the operative nesting limit.
