# Skill refresh on 21 December 2026

## What to restore

The public snapshot contains 18 personal skills. The [private Film Studio reference](film-studio-workflow.md) explains the nineteenth link.
The global Codex and Claude instructions no longer request Graphify.
The installation removed the shared skill, its managed Claude link, and both CLI entry points.
Existing project graphs and local excludes stayed in place. Slopo still ignores old generated graph directories.

Use the [Runpod plugin procedure](../README.md#runpod-plugin) instead of copying the eight old personal skills.
The installed plugin provides 18 skills. Two entry points changed names.
This migration does not install a cloud provider or provision resources.

| Component | Source and local choice |
| --- | --- |
| [Claude Collab](../codex/skills/claude-collab/SKILL.md) | Explicit requests can select Opus or Fable. The bridge checks model evidence and rejects conflicting or missing evidence. |
| [Ponytail](ponytail-installation.md) | 5.4.0 with a local Node 24 launcher. The companion reads the clean source and permits six text-only selections. |
| [Slopo](slopo-source-lock.json) | 0.9.1 on Python 3.12. The local model, 768 dimensions, digest, thresholds, and commit gate remain in place. |
| [Caveman](https://github.com/JuliusBrussee/caveman/tree/35c0b3066f039a5e49f07faec2585270da15e37f) | CLI 5.1.0 and six matching binaries. The three original voice instructions are unchanged. The local README links point to the pinned source. |
| [Level Design](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/2edd54a2af7234030770e862b155057df79988be/skills/disciplines/level-design) | Updated playtest guidance, original license and notice, plus Codex metadata. |
| [One-Pass Simplifier](../codex/skills/one-pass-simplifier/SKILL.md) | Existing personal instructions and a Codex invocation example. |
| [Text to Speech](https://github.com/elevenlabs/skills/tree/0b96c4747da23706eb3dcd1a305f3424417d3c10/text-to-speech) | Updated voice guidance. Check the process environment and then only the required key in `~/.env`. No automatic onboarding. |
| [Architecture review](../codex/skills/improve-codebase-architecture/PROVENANCE.md) and [design](../codex/skills/codebase-design/PROVENANCE.md) | Keep direct work as the default. Use fresh context if the active policy selects a worker. |
| [GitHub comments](../codex/skills/gh-address-comments/SKILL.md) | Query the pull request repository even on a fork. Stop each completed connection and reject cursors that do not advance. |
| [Repo Modernizer](../codex/skills/repo-modernizer/SKILL.md) | The unfilled template uses `SKILL.md.template`. Only rendered skills use `SKILL.md`. |

## Verification

A fresh bundled Codex App Server returned 19 personal entries and no discovery errors.
It listed seven Ponytail and 18 Runpod entries. The existing `hatch-pet` disable rule remained active.
All 19 personal links resolved to their original directories from Claude.
The first synchronization removed only the retired Graphify link. The second made no changes.

The Codex skill validator accepted 16 of the 19 personal entries.
It rejects original frontmatter fields in `megacave`, `ultracave`, and `untangle-codebase`.
Keep the upstream Claude invocation controls. Removing them would change when Claude may select these skills.
The validator also flags seven plugin entries. The installed managers own their metadata.
The fresh listing demonstrates discovery only.

| Check | Observed result |
| --- | --- |
| GitHub CLI fixture | Correct IDs and order on empty and unequal pages. Detected missing and repeated cursors. Used the target repository for fork PRs. |
| Restricted companion | 153 simulated workflows passed. All six pinned selections passed preflight, individually and together. Altered content and the tool-dependent PR skill failed preflight. |
| Slopo CLI | 35 commands passed in a disposable worktree fixture. The 13 synthetic embedding requests stayed on loopback without authorization headers. |
| Caveman | Matched six binary hashes. A synthetic failing command kept its error and exit code 7. Retrieval restored all 100 repeated lines. |
| Ponytail | 248 main tests and 30 Pi tests passed. One Windows-only test was skipped on macOS. Installed launchers passed in both shell environments with isolated homes. |
| Restore | Verified a missing private source, conflicting directory, broken link, clean installation, and repeat installation. Rebuilt the local Ponytail package from its patch. |

These checks used synthetic data. They do not measure quota savings or prove live provider access.
The new Ponytail hooks require [native trust review](ponytail-installation.md#native-hook-review) before normal use.

## Repeat the checks

From the repository root, run the offline fixtures with Python 3.12.
The bridge and Slopo fixtures create private test output. Keep the results you need and remove the disposable workspaces afterward.

```sh
python3.12 -B tests/check_github_comments.py
python3.12 -B tests/check_normal_policy.py --live "$HOME/.codex"
python3.12 -B codex/skills/claude-collab/scripts/test_bridge.py --case all
evidence="$(mktemp -d)"
python3.12 -B codex/skills/slopo-review/tests/workflow.py --slopo "$HOME/.local/bin/slopo" --output "$evidence/slopo"
```

See the [local Slopo workflow](../codex/skills/slopo-review/references/workflow.md) for the separate real commit review.
