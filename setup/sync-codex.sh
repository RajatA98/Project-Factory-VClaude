#!/usr/bin/env bash
# Regenerates Codex's copies of the factory commands from .claude/commands/.
# Run this after editing any command, so Codex never drifts from Claude Code.
# Usage: bash setup/sync-codex.sh
#
# For each command <name>.md it (over)writes exactly three files:
#   ~/.codex/prompts/<name>.md                          the command text only
#   ~/.codex/skills/<name>/SKILL.md                     as a Codex skill
#   ~/.agents/skills/source-command-<name>/SKILL.md     as a shared agent skill
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

python3 -I - "$REPO/.claude/commands" "$HOME" <<'EOF'
import os, re, sys

commands_dir, home = sys.argv[1], sys.argv[2]
count = 0
for filename in sorted(os.listdir(commands_dir)):
    if not filename.endswith(".md"):
        continue
    name = filename[:-3]
    text = open(os.path.join(commands_dir, filename), encoding="utf-8").read()
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not match:
        sys.exit(f"{filename}: no frontmatter block, refusing to guess")
    frontmatter, body = match.groups()
    found = re.search(r"^description:\s*(.*)$", frontmatter, re.M)
    if not found:
        sys.exit(f"{filename}: no description in frontmatter")
    description = found.group(1).strip().strip('"').replace('"', '\\"')

    targets = {
        f"{home}/.codex/prompts/{name}.md": body,
        f"{home}/.codex/skills/{name}/SKILL.md":
            f'---\nname: {name}\ndescription: "{description}"\n---\n{body}',
        f"{home}/.agents/skills/source-command-{name}/SKILL.md":
            f'---\nname: "source-command-{name}"\ndescription: "{description}"\n---\n\n'
            f"# source-command-{name}\n\n"
            f"Use this skill when the user asks to run the migrated source command `{name}`.\n\n"
            f"## Command Template\n{body}",
    }
    for path, content in targets.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
    count += 1
# Commands that no longer exist: remove the copies this script made earlier.
for name in ("test-qa",):
    for path in (f".codex/prompts/{name}.md", f".codex/skills/{name}/SKILL.md", f".agents/skills/source-command-{name}/SKILL.md"):
        full = os.path.join(home, path)
        if os.path.isfile(full):
            os.remove(full)
            if path.endswith("SKILL.md") and not os.listdir(os.path.dirname(full)):
                os.rmdir(os.path.dirname(full))
print(f"synced {count} commands to Codex")
EOF
