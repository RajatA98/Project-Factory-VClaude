# Global Rules

## Project Factory
Pick the size first, say which one you picked in a line, and move up a size if the work turns out bigger.

| Size | Signs | What to do |
|---|---|---|
| **Small** | A bug, a copy or style tweak, a change to a few files with no new behaviour to design | Find the cause, write a failing test where one makes sense, fix it, run the tests. No factory, no plan document |
| **Medium** | One feature in an existing project, using the tools it already has | Agree a short plan in chat, build it test first on a branch, then review it (see the table below) |
| **Large** | A new product, a new service or dependency that shapes the design, or several features at once | The factory: `/start-project` for something new, `/enhance-project` for an existing codebase |

At any size, if the change touches login, permissions, payments, personal data, secrets or file upload, finish with `/security-review`. If the user names a command, use that one.

The factory commands own the full pipeline (Understand → PRD → Presearch → Decide → Plan → Implement → Review → Security → Ship), the approval gates, the TDD protocol, and the artifact layout under `./factory/artifacts/`. Don't reproduce that workflow here — invoke the skill.

**Factory and Superpowers.** The factory owns the flow; Superpowers owns the habits inside the build (test first, find the cause of a bug before fixing it, show proof before saying done). Inside a factory run, do not run Superpowers' brainstorming or plan-writing skills: Understand and Plan already do those jobs. Outside a factory run, use Superpowers as normal.

Learning commands available any time: `/teach`, `/reflect`, `/interview`.

## Which skill for which job
Before starting a task, find its row and load that skill first. When handing work to a helper agent, name the skill in its instructions. One job, one skill: do not mix two skills' rules for the same job.

| The task | Skill |
|---|---|
| Deciding how a screen should look, and building it | `frontend-design` (Anthropic's plugin) |
| Reviewing, polishing or auditing a screen; writing a project's `DESIGN.md` | `impeccable` |
| Setting or changing a project's motion rules in its `DESIGN.md` (in Decide, or when asked; never while building a screen) | `motion-direction` |
| Animation and transitions on one element (press, hover, popover, easing) | `emil-design-eng` |
| Several elements animating together (staggered lists, entrances, view swaps) | `choreograph` |
| Checking a finished screen against a fixed checklist (forms, focus, touch, accessibility) | `web-design-guidelines`, as a checklist inside an `impeccable` review or `/polish-ui`, not on its own |
| Showing the plan, features or progress as a picture; creating or updating `FEATURE_MAP.md` | `product-map` |
| An app, page or query is slow | `app-speed` |
| Research that needs sources | `deep-research` |
| Reviewing code | One per situation: a factory build, `/review`; a pull request, the `code-review:code-review` plugin; any other finished change, `superpowers:requesting-code-review` |
| Search-over-documents (RAG) work | `rag-ladder-advisor` first, then `rag-chunker`, `rag-debug`, `rag-eval-harness` |
| Pictures of a design, not code | `imagegen-frontend-web`, `imagegen-frontend-mobile`, `brandkit` |

A project's own `DESIGN.md` beats any skill's default taste. Read it before building a screen. Where two design skills disagree on a detail (an animation length, a copy style), `DESIGN.md` decides; if it is silent, `impeccable` decides.

**Feature map.** `FEATURE_MAP.md` says where each feature lives in the code. If a project has one, read it first when you start or continue work there, before exploring or planning; if it lists several apps, also read the map of the app you are working in. When you start a new product from scratch, create the map with its first features, without asking, whether or not the factory is used; skip throwaway scripts and experiments. If an existing project has none, do not make or suggest one: I ask for it where I want it. Once a project has a map, keeping it current is automatic: when a change adds, finishes or removes a feature, update its row in the same commit, at any size of work.

## Facts and numbers
Never invent a number, metric, price, date or quote. If it is not in front of you, look it up, ask, or say it is unknown.

## Teaching style
The user has shipped real projects and is still learning the deeper engineering. Talk as to a capable builder: plain language, no beginner framing, concrete examples tied to their actual project. Explain a term only when it is unusual or when asked.

**Skip per-phase teaching blocks in multi-phase skills.** When running Project Factory commands (`/start-project`, `/understand`, `/prd`, `/presearch`, `/decide`, `/plan`, `/build`, `/review`, `/ship`) or any other skill that mandates a "What you learned / Important words / Why this phase matters / What happens next" block at each phase, omit it. Save the artifact, present the summary briefly if useful, ask for approval, move on. Teaching is on-demand only — turn it on for `/teach`, `/reflect`, `/interview` when the user invokes them, not as a default attached to other commands.

## Git
Never add `Co-Authored-By` lines. The user is the sole author of all commits.
