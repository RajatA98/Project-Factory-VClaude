# Skills and plugins from other people

These are not stored in this repo. This list says what each one is for and
where to get it again on a new computer. "Source not recorded" means the
install left no record of where it came from; the name in brackets is my best
understanding and should be checked before reinstalling.

## Skills (in `~/.claude/skills/`)

| Skill | Its one job | Source |
|---|---|---|
| `impeccable` | Design review, polish, accessibility audit, writing `DESIGN.md` | Source not recorded (believed `impeccable.style`, `github.com/pbakaus/impeccable`). Version 4.3.1, Apache 2.0 |
| `emil-design-eng` | Animation and interaction details on one element | `github.com/emilkowalski/skills`, folder `skills/emil-design-eng`, commit `82d613b`. MIT. Copied by hand |
| `choreograph` | Several elements animating together. `emil-design-eng` refers to it | Same repo, folder `skills/choreograph`, commit `82d613b`. MIT. Copied by hand |
| `web-design-guidelines` | A fixed checklist for reviewing a screen | `github.com/vercel-labs/agent-skills`, folder `skills/web-design-guidelines`, commit `18e8440`. README says MIT. Copied by hand |
| `imagegen-frontend-web` | Pictures of website designs | Source not recorded (the "Taste Skill" collection, believed `github.com/Leonxlnx/taste-skill`) |
| `imagegen-frontend-mobile` | Pictures of mobile app screens | Source not recorded (same collection) |
| `brandkit` | Pictures of brand boards and logo systems | Source not recorded (same collection) |
| `full-output-enforcement` | Forces complete, untruncated output. Switched off | Source not recorded (same collection) |
| `design-taste-frontend` | Design direction and building screens. Switched off: Anthropic's `frontend-design` plugin has this job now | Source not recorded (same collection) |
| `deep-research` | Research with sources | `github.com/199-biotechnologies/claude-deep-research-skill` |
| `code-review` | Reviewing code. Switched off: `/review`, the `code-review` plugin and Superpowers cover this job | `github.com/supercent-io/skills-template` |

`deep-research` and `code-review` are installed in `~/.agents/skills/` and
linked into `~/.claude/skills/`.

## Plugins switched on everywhere

| Plugin | Its job | Marketplace |
|---|---|---|
| `frontend-design` | Design direction and building screens. Made by Anthropic | `claude-plugins-official` |
| `superpowers` | Working habits: brainstorm, plan, test first, debug | `claude-plugins-official` |
| `claude-council` | Second opinions from other AI models | `hex-plugins` (`github.com/hex/claude-marketplace`) |
| `code-review` | Reviewing a pull request | `claude-plugins-official` |
| `skill-creator` | Writing and testing my own skills | `claude-plugins-official` |
| `github` | Working with GitHub | `claude-plugins-official` |
| `playwright` | Driving a browser for screenshots and tests | `claude-plugins-official` |

## Plugins installed but off, switched on per project

The factory's Decide phase switches these on inside a project that uses the
tool: `claude plugin enable <name> --scope project`.

| Plugin | Marketplace |
|---|---|
| `stripe`, `supabase`, `vercel`, `linear`, `figma` | `claude-plugins-official` |
| `product-management` | `knowledge-work-plugins` (`github.com/anthropics/knowledge-work-plugins`) |
| `rea` | `rea` (`github.com/morluto/rea`) |

## Automatic design checks

`impeccable` comes with two automatic checks (called hooks): a quick one after Claude edits a file, and a fuller one when Claude finishes a turn. They are set in the `hooks` part of my user settings so they run in every project. They do nothing in a project with no screen files.

## About `settings.example.json`

It is a cleaned copy of my own settings, for reference. The `permissions`
block is my own very open choice (Claude may edit files and run commands
without asking). Do not copy it without deciding that for yourself.
