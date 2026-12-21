---
name: one-pass-simplifier
description: Find, implement, and verify one behavior-preserving simplification in a repository. Use when the user asks an agent to discover and apply one concrete cleanup. Use the requested feature, fix, or review workflow for those tasks.
---

# One-Pass Simplifier

Return one small patch with verification evidence, or report why the pass produced no patch.

1. Record the original Git revision and status. Follow the repository instructions. Use an isolated Git worktree when available. Use the supplied workspace if it is already isolated.
2. Choose one simplification with a concrete benefit. Read the callers and relevant tests. Prefer removing needless work, indirection, or duplicated rules. Use [code-simplifier](../code-simplifier/SKILL.md) for local refinements. Use [codebase-design](../codebase-design/SKILL.md) when a module boundary affects the choice.
3. Name the benefit and the observable contract before editing. Include relevant outputs, errors, ordering, and side effects. Run a focused baseline check through the public entry point when practical. Use the same inputs for the two revisions.
4. Make the smallest patch that delivers the benefit. Preserve the contract, including compatibility for existing data when relevant. Keep existing test assertions intact.
5. Run the same check on the patched code. Compare relevant behavior and inspect the diff for unrelated changes. If verification exposes a regression or cannot establish a material contract, remove only this pass's edits and report the reason.
6. Report the original revision, patch location, benefit, commands and inputs, observed results, and coverage limits. Save repeatable evidence for end-to-end checks. Keep the patch and required evidence when you remove temporary worktrees.

Stop after one verified simplification. If the scoped search finds no worthwhile change with a credible check, report the strongest finding and return an empty diff.
