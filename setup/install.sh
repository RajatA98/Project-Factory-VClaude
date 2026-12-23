#!/usr/bin/env bash
# Links this repo's setup files into ~/.claude so there is one copy of each.
# Safe to run again: it only changes what is missing or wrong.
# Usage: bash setup/install.sh          (create the links)
#        bash setup/install.sh --list   (print the link table and exit)
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLAUDE_HOME="$HOME/.claude"

if [ ! -f "$REPO/.claude/commands/start-project.md" ]; then
  echo "This script must live inside the Project Factory repo (start-project.md not found under $REPO)." >&2
  exit 1
fi

# The link table: one "source in repo <TAB> path under ~/.claude" per line.
links() {
  # Global rules
  [ -f "$REPO/setup/CLAUDE.md" ] && printf '%s\t%s\n' "setup/CLAUDE.md" "CLAUDE.md"
  # My own skills, one link per skill folder
  for d in "$REPO"/setup/skills/*/; do
    [ -f "${d}SKILL.md" ] || continue
    name="$(basename "$d")"
    printf '%s\t%s\n' "setup/skills/$name" "skills/$name"
  done
  # Automatic checks (hooks). settings.json decides which ones run.
  for f in "$REPO"/setup/hooks/*.py; do
    [ -f "$f" ] || continue
    printf '%s\t%s\n' "setup/hooks/$(basename "$f")" "hooks/$(basename "$f")"
  done
  # Factory commands
  for f in "$REPO"/.claude/commands/*.md; do
    name="$(basename "$f")"
    printf '%s\t%s\n' ".claude/commands/$name" "commands/$name"
  done
}

if [ "${1:-}" = "--list" ]; then links; exit 0; fi

BACKUP="$CLAUDE_HOME/backups-setup/$(date +%Y%m%d-%H%M%S)"

link() {
  local src="$REPO/$1" dst="$CLAUDE_HOME/$2"
  if [ ! -e "$src" ]; then echo "skip (missing in repo): $1"; return; fi
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then return; fi
  # If a parent folder is itself linked into the repo, the two paths are the
  # same file already: leave it alone rather than moving the repo's own file.
  if [ -e "$dst" ] && [ "$dst" -ef "$src" ]; then return; fi
  mkdir -p "$(dirname "$dst")"
  if [ -L "$dst" ]; then
    rm "$dst"                       # a link pointing somewhere else or nowhere
  elif [ -e "$dst" ]; then
    mkdir -p "$BACKUP/$(dirname "$2")"
    mv "$dst" "$BACKUP/$2"          # a real file or folder: keep a copy
    echo "backed up: ~/.claude/$2 -> $BACKUP/$2"
  fi
  ln -s "$src" "$dst"
  echo "linked: ~/.claude/$2 -> $src"
}

links | while IFS=$'\t' read -r src dst; do link "$src" "$dst"; done
# Remove links into this repo whose file is gone (a command or skill I deleted).
for l in "$CLAUDE_HOME"/commands/*.md "$CLAUDE_HOME"/skills/*; do
  [ -L "$l" ] && [ ! -e "$l" ] || continue
  case "$(readlink "$l")" in "$REPO"/*) rm "$l"; echo "removed dead link: ${l/#$HOME/~}";; esac
done
echo "done"
