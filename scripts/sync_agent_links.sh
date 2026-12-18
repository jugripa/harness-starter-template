#!/usr/bin/env bash
# Mirrors the Antigravity layout (.agents/) into Claude Code's layout (.claude/) with relative symlinks.
#   .agents/skills/<name>/SKILL.md        -> .claude/skills/<name>
#   .agents/skills/<group>/<name>/SKILL.md -> .claude/skills/<name>   (e.g. bmad/*, flattened)
#   .agents/workflows/                     -> .claude/commands
# .agents/ stays the single source of truth. Safe to re-run; prunes dangling links. Silent on success.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/.agents/skills"
DST="$ROOT/.claude/skills"
mkdir -p "$DST"

# Remove links whose target disappeared
find "$DST" -maxdepth 1 -type l ! -exec test -e {} \; -delete

link() { # $1 = skill dir relative to .agents/skills
  local name; name="$(basename "$1")"
  local target="../../.agents/skills/$1"
  if [ -L "$DST/$name" ]; then
    [ "$(readlink "$DST/$name")" = "$target" ] && return 0
    rm "$DST/$name"
  elif [ -e "$DST/$name" ]; then
    echo "sync_agent_links: $DST/$name exists and is not a symlink; skipping" >&2
    return 0
  fi
  ln -s "$target" "$DST/$name"
}

for d in "$SRC"/*/; do
  rel="${d#"$SRC"/}"; rel="${rel%/}"
  if [ -f "$d/SKILL.md" ]; then
    link "$rel"
  else
    for sub in "$d"*/; do
      [ -f "$sub/SKILL.md" ] && { s="${sub#"$SRC"/}"; link "${s%/}"; }
    done
  fi
done

CMD="$ROOT/.claude/commands"
if [ ! -e "$CMD" ] && [ ! -L "$CMD" ]; then
  ln -s ../.agents/workflows "$CMD"
fi
