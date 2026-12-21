# Restore the private Film Studio skill

The skill and its references belong to the private Film Studio checkout.
Keep its directory structure intact. This lets relative links resolve inside that checkout.
The public configuration contains only this reference. Never copy the linked directory into the public snapshot.

If you have access, set `FILM_STUDIO_ROOT` to the absolute path of your existing private checkout.
First restore the shared skills and Claude Collab. Then run the following in a shell.

```sh
(
  set -eu
  : "${FILM_STUDIO_ROOT:?Set FILM_STUDIO_ROOT to your local checkout}"
  root="$(cd "$FILM_STUDIO_ROOT" && pwd -P)"
  source_dir="$root/agent/skills/film-studio-workflow"
  target="$HOME/.codex/skills/film-studio-workflow"
  test -f "$source_dir/SKILL.md"
  mkdir -p "$HOME/.codex/skills"
  if [ -e "$target" ] || [ -L "$target" ]; then
    if [ ! -L "$target" ] || [ ! "$target" -ef "$source_dir" ]; then
      printf '%s\n' "Existing skill differs. Preserve it and resolve the conflict first." >&2
      exit 1
    fi
  else
    ln -s "$source_dir" "$target"
  fi
  python3 "$HOME/.codex/skills/claude-collab/scripts/bridge.py" sync-skills
  test "$HOME/.claude/skills/film-studio-workflow" -ef "$source_dir"
)
```

If an older restore left a directory at the target, compare it with the private skill first.
Move it to a private backup if you choose to replace it. Repeat the command.
If you lack the private checkout, skip this skill. The other skills remain usable.
In new sessions, use `$film-studio-workflow` in Codex or `/film-studio-workflow` in Claude Code.
