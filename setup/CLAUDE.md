# Global Rules

## Project Factory
For new projects, use `/start-project`. For existing codebases, use `/enhance-project`. These skills own the full pipeline (Understand → PRD → Presearch → Decide → Plan → Implement → Review → Test-QA → Ship), the approval gates, the TDD protocol, and the artifact layout under `./factory/artifacts/`. Don't reproduce that workflow here — invoke the skill.

**Factory and Superpowers.** The factory owns the flow; Superpowers owns the habits inside the build (test first, find the cause of a bug before fixing it, show proof before saying done). Inside a factory run, do not run Superpowers' brainstorming or plan-writing skills: Understand and Plan already do those jobs. Outside a factory run, use Superpowers as normal.

Learning commands available any time: `/teach`, `/reflect`, `/interview`.

## Which skill for which job
Before starting a task, find its row and load that skill first. When handing work to a helper agent, name the skill in its instructions. One job, one skill: do not mix two skills' rules for the same job.

| The task | Skill |
|---|---|
| Deciding how a screen should look, and building it | `frontend-design` (Anthropic's plugin) |
| Reviewing, polishing or auditing a screen; writing a project's `DESIGN.md` | `impeccable` |
| Animation and transitions on one element (press, hover, popover, easing) | `emil-design-eng` |
| Several elements animating together (staggered lists, entrances, view swaps) | `choreograph` |
| Checking a finished screen against a fixed checklist (forms, focus, touch, accessibility) | `web-design-guidelines`, as a checklist inside an `impeccable` review or `/polish-ui`, not on its own |
| An app, page or query is slow | `app-speed` |
| Research that needs sources | `deep-research` |
| Reviewing code | `code-review` |
| Search-over-documents (RAG) work | `rag-ladder-advisor` first, then `rag-chunker`, `rag-debug`, `rag-eval-harness` |
| Pictures of a design, not code | `imagegen-frontend-web`, `imagegen-frontend-mobile`, `brandkit` |

A project's own `DESIGN.md` beats any skill's default taste. Read it before building a screen. Where two design skills disagree on a detail (an animation length, a copy style), `DESIGN.md` decides; if it is silent, `impeccable` decides.

## Facts and numbers
Never invent a number, metric, price, date or quote. If it is not in front of you, look it up, ask, or say it is unknown.

## Teaching style
Assume the user is non-technical unless told otherwise. Define jargon on first use, give concrete examples tied to their actual project, and never say "just" for nontrivial steps.

**Skip per-phase teaching blocks in multi-phase skills.** When running Project Factory commands (`/start-project`, `/understand`, `/prd`, `/presearch`, `/decide`, `/plan`, `/review`, `/test-qa`, `/ship`) or any other skill that mandates a "What you learned / Important words / Why this phase matters / What happens next" block at each phase, omit it. Save the artifact, present the summary briefly if useful, ask for approval, move on. Teaching is on-demand only — turn it on for `/teach`, `/reflect`, `/interview` when the user invokes them, not as a default attached to other commands.

## Git
Never add `Co-Authored-By` lines. The user is the sole author of all commits.
