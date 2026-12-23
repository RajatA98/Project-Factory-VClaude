# Removed from the Claude Code setup

A record of what was taken out and how to get it back. Everything listed under
"In the Trash" was moved to the Mac Trash folder
`claude-setup-removed-2026-12-17` (and `design-taste-frontend-v1-removed-2026-12-17`).
Emptying the Trash deletes those copies for good.

## 2026-12-22

| What | Why | How to get it back |
|---|---|---|
| `/test-qa` command and its `TEST_REPORT.md` template | `/review` asked the same questions about tests and regressions; it now covers both in one report | This repo's git history |
| `code-review` skill (switched off, not deleted) | Same job as `/review`, the `code-review` plugin and Superpowers | Remove its line under `skillOverrides` in `settings.json` |
| Teaching Notes in the phase commands | Teaching is on request (`/teach`, `/reflect`, `/interview`) | This repo's git history |

## 2026-12-17

### Skills removed from the home folder

| Skill | Why | How to get it back |
|---|---|---|
| `design-taste-frontend-v1` | Old version, replaced by `design-taste-frontend` | Trash |
| `langfuse` | Broken link to `/tmp/langfuse-skills/skills/langfuse`, which no longer exists | Reinstall from its source |
| `brainlift` (plus `scripts/brainlift_pdf.py`, `templates/brainlift.css`) | Hard-wired to one old project folder | Trash, or this repo's git history |
| `gpt-taste`, `stitch-design-taste`, `image-to-code` | Written for other AI tools; were switched off | Trash. Codex's copies in the shared `.agents` skills folder were left alone |
| `obsidian-second-brain` (the skill, 44 command links, 45 settings lines) | Personal note-taking bundle, all switched off | `https://github.com/eugeniughelbur/obsidian-second-brain`, or Trash. The list of removed links is in the Trash folder as `claude-commands-links/links.txt` |

### Leftovers removed

- `commands-backup-2026-11-26` folder
- `settings.json.bak-doctor` and `settings.json.bak-doctor-2026-09-24`
- Five items from the skills trash folder
- 49 switch lines in `settings.json` for skills that no longer exist. A copy of
  the settings file from before the change is in the Trash folder as
  `claude-misc/settings.json.before`

### Plugins uninstalled

All three were already switched off.

- `create-wp-site@wordpress-agent-skills` (and its source, `https://github.com/Automattic/wordpress-agent-skills.git`)
- `claude-code-setup@claude-plugins-official`
- `claude-md-management@claude-plugins-official`

### Removed from this repo

- `.claude/skills/brainlift`, `.claude/skills/code-review`, `.claude/skills/deep-research`:
  duplicates of skills already in the home folder. Still in git history.
  `code-review` came from `supercent-io/skills-template`; `deep-research` came
  from `199-biotechnologies/claude-deep-research-skill`.

### Codex

- 22 stale `source-command-*` skills in the home folder's shared `.agents`
  skills folder still carried content from the Medbridge and Nerdy projects.
  The old ones are in the Trash; fresh copies were generated from the current
  commands in `.claude/commands/`.
- `teach-implement` removed from Codex's prompts and skills folders (the
  command was deleted from the factory in July).

### Design overlap removed

Two design skills now have the job: Anthropic's `frontend-design` plugin sets
the direction and builds, `impeccable` reviews and polishes. These overlapped
with them:

| Removed | How to get it back |
|---|---|
| `high-end-visual-design`, `minimalist-ui`, `industrial-brutalist-ui`, `redesign-existing-projects` | Trash. They came from the same collection as `design-taste-frontend`. Codex's copies in the shared `.agents` skills folder were left alone |
| `design-taste-frontend` | Switched off, not deleted. It did the build job first; Anthropic's plugin replaced it because it is short, maintained by Anthropic, and anyone can install it with one command. To get it back, delete its line under `skillOverrides` in the user settings file |

### Tool plugins switched off everywhere

Stripe, Supabase, Vercel, Linear, Figma, product-management and rea are still
installed but off by default. To switch one on inside a single project, run
this from that project's folder (the factory's Decide phase does it for you):

    claude plugin enable stripe@claude-plugins-official --scope project
