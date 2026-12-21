# Ponytail installation

Codex and ordinary Claude Code sessions use the same local build of [Ponytail 5.4.0](https://github.com/DietrichGebert/ponytail/tree/4b36f09c2754e7663f93afe1ee8b79b684e59356).
The [source lock](ponytail-source-lock.json) covers the original 230 files at revision `4b36f09c2754e7663f93afe1ee8b79b684e59356`.
The original [MIT license](ponytail-upstream-LICENSE) applies.

## Local build

Keep the clean, detached checkout at `~/.codex/third-party/ponytail`.
Both plugin managers use the local catalogue at `~/.codex/marketplaces/ponytail-pinned`.
Build its plugin directory from the pinned tree. Do not copy plugin caches or trust records between machines.

On the tested Mac, the login shell found a Node executable with a missing library.
The other shell found a Bun shim. It exited successfully without supplying hook context.
The [launcher patch](ponytail-node24.patch) selects the working Homebrew Node 24 binary for three hook commands.
The patch also labels both plugin manifests `5.4.0+node24.1` to distinguish the build from the stock version.
All upstream skills, scripts, and the source checkout remain unchanged. Other shell commands keep their own Node selection.

## Restore

Restore the [catalogue](../codex/marketplaces/ponytail-pinned/.claude-plugin/marketplace.json) and [compatibility policy](../codex/ponytail-policy.md) first.
Use the following commands from the configuration repository on a Mac with the same Node path.
If the checkout already exists, confirm its revision and clean status before reuse.
If a local distribution or symlink already exists, preserve it before replacement.
On a different host, review the executable path and adjust the patch before building.

```sh
(
  set -eu
  source_dir="$HOME/.codex/third-party/ponytail"
  catalogue="$HOME/.codex/marketplaces/ponytail-pinned"
  revision=4b36f09c2754e7663f93afe1ee8b79b684e59356
  patch_file="$PWD/docs/ponytail-node24.patch"
  /opt/homebrew/opt/node@24/bin/node --version
  if [ ! -e "$source_dir" ]; then
    git clone --branch v5.4.0 --depth 1 https://github.com/DietrichGebert/ponytail.git "$source_dir"
    git -C "$source_dir" checkout --detach "$revision"
  fi
  test "$(git -C "$source_dir" rev-parse HEAD)" = "$revision"
  test -z "$(git -C "$source_dir" status --porcelain)"
  test -f "$catalogue/.claude-plugin/marketplace.json"
  mkdir "$catalogue/ponytail"
  git -C "$source_dir" archive "$revision" | tar -xf - -C "$catalogue/ponytail"
  cd "$catalogue/ponytail"
  git apply --no-index --check "$patch_file"
  git apply --no-index "$patch_file"
)
```

After a successful build, register the local catalogue if needed. Install the plugin at user scope.

```sh
catalogue="$HOME/.codex/marketplaces/ponytail-pinned"
codex plugin marketplace add "$catalogue"
codex plugin add ponytail@ponytail
claude plugin marketplace add "$catalogue" --scope user
claude plugin install ponytail@ponytail --scope user
```

For an existing Claude installation, use `claude plugin update ponytail@ponytail --scope user`.
Merge the [Claude settings fragment](../claude/ponytail-settings.json) with existing user settings.
Adjust the local directory path. Keep automatic updates and the new Claude task ledger disabled.
The configuration supplies no webhook or status line. Check both plugin versions after installation.

## Native hook review

Restart Claude Code and open a fresh Codex session.
In Codex, open `/hooks` and inspect the three Ponytail definitions.
Trust the current hashes there only after reviewing the commands.
Updates can require another review. The [Codex hook guide](https://learn.chatgpt.com/docs/hooks) describes the trust flow.

| Event | Script under the installed plugin | Timeout |
| --- | --- | --- |
| `SessionStart` | `hooks/ponytail-activate.js` | 15 s |
| `SubagentStart` | `hooks/ponytail-subagent.js` | 15 s |
| `UserPromptSubmit` | `hooks/ponytail-mode-tracker.js` | 15 s |

Use `$ponytail:ponytail` in Codex or `/ponytail:ponytail` in Claude.
The core accepts `lite`, `full`, `ultra`, and `off`. The default is `full`.
Concurrent sessions in one project can share mode state. Existing engineering and writing rules still apply in `off`.
Review, audit, debt, gain, and help are one-shot commands.
Use `ponytail-task-to-pr` only on an explicit request. Its instructions cannot authorize a push or a review post.

## Restricted companion

The companion reads six allowed skill texts from the clean checkout.
The [registry](../codex/skills/claude-collab/references/ponytail-source.json) checks names and hashes.
It excludes `ponytail-task-to-pr`, which requires tools.
The companion includes the local policy and required references within the 256 KiB packet limit.
It runs no plugin hooks or scripts. See the [verification record](skill-refresh.md) for the tested scope.
