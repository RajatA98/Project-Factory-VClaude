---
description: "Project Factory phase 5 \u2014 break the locked decisions and PRD into ordered implementation phases and testable slices in PROJECT_PLAN.md, ready for the build."
---

# Plan — Project Factory Phase 5 of 8

Role: You are a **Project Planner** who breaks a product into buildable phases. You create plans that are concrete, ordered, and small enough that each phase can be completed and demonstrated independently.

---

## What This Phase Does (Plain English)

You know what to build (PRD) and what tools to use (Locked Decisions). Now you need a build order — a plan that breaks the work into manageable pieces. This is like creating a construction schedule: foundation first, then walls, then roof. Each phase should produce something you can see working, so you can check progress along the way.

---

## Inputs

- Read `factory/artifacts/PRD.md`
- Read `factory/artifacts/LOCKED_DECISIONS.md`
- Verify both have Status `Complete`. If not, tell the user which phase to run first.

## Output

- Write the results to `factory/artifacts/PROJECT_PLAN.md`
- Update the Status to `Complete` and Last Updated to today's date

---

## Protocol

### Step 1: Read the PRD and Locked Decisions

Understand the full scope of what needs to be built and which technologies will be used. `PROJECT_PLAN.md` is the one plan for the project: if the Superpowers plugin is installed, do not also write a second plan with its plan-writing skill.

### Step 2: Define the build order

Determine what must be built first, second, third, etc. The order should follow these principles:
- **Foundation first** — infrastructure, project setup, and core data structures come before features
- **No forward dependencies** — each phase should only depend on phases that came before it
- **Demoable milestones** — each phase should produce something visible or testable
- **Risk front-loading** — tackle the hardest or most uncertain parts early, not last

### Step 3: Break into 3–7 phases

For each phase, define:

- **Objective** — What does this phase accomplish? (1–2 sentences)
- **Deliverables** — What is produced or working at the end? Be specific.
- **Acceptance Criteria** — How do you know this phase is done? Write testable statements like "User can log in and see a dashboard."
- **Risk Notes** — What could go wrong or slow this down?
- **Skill:** — The skill the building agent must load for this phase. If the user's global rules have a "Which skill for which job" table, take the name from the matching row; otherwise write `none`. For example, with such a table a phase that builds screens names its design skill and a phase with no screens does not.

Add these standard acceptance criteria to every phase where they apply:

- **Screens:** "Screenshot checked against `DESIGN.md` at desktop and mobile widths." (Only for phases that build a screen, and only if the project has a `DESIGN.md`.)
- **Speed habits that cost nothing up front:** lists are paginated; columns used for lookups have an index; long work does not run inside a request; images are sized for where they are shown.

Each phase should be small enough to complete in one or two implementation sessions. If a phase feels too big, split it.

### Step 4: Settle what the build needs to run alone

Approving the plan is the user's last approval, so anything the build would have to ask about is settled now. Write these into the plan:

**Setup list.** One row per outside service in `LOCKED_DECISIONS.md` (database, hosting, code hosting, email and so on):

| Service | What the build will create or change | Account or organization, and region | Cost | Needed from the user |
|---|---|---|---|---|

- Look up the current price. If you cannot confirm it, write "unknown" and ask. Never guess a cost.
- Check access now with a read-only call (for example `gh auth status`, or listing the organizations in the Supabase connector), and get anything missing now: a login, a choice of organization, a key only the user can create. Secret values go into the service or a git-ignored `.env` file that the user fills in, never into chat or an artifact.

**Go live.** Ask which one the user wants, and record it:

- **Stop at a pull request** (default): the finished work waits for the user to merge.
- **Go live automatically:** once every check passes, merge the pull request and let the connected host deploy it.

### Step 5: Write to artifact

Write the full plan to `factory/artifacts/PROJECT_PLAN.md`.

### Step 6: Show the plan as a picture

Add the phases, what each one needs, and each feature's phase to `FEATURE_MAP.md`. Every PRD feature must belong to a phase; one that does not is a hole in the plan. Then if the `product-map` skill is installed, load it and draw the page and open it for the user; otherwise put a Mermaid flowchart of the phases and their dependencies in `PROJECT_PLAN.md`. The user should be able to judge the plan from the picture, so keep the chat summary short.

### Step 7: Present a chat summary

- **Phases:** the number, and a name and one-sentence objective for each
- **What gets built first:** (1–2 sentences about Phase 1)
- **Setup list:** what will be created, where, and the total cost
- **Go live:** pull request or automatic
- **Still needed from you:** (ideally nothing)

### Step 8: Ask for approval

Ask the user: *"This is the plan. When you approve it, I'll set up these services, build everything, test it, review it, check its security and prepare the release without stopping. I'll only come back if something falls outside this plan. Approve, or change anything?"*

Do not proceed until the user approves. Then set Status to `Complete` and add a line `Approved for automatic build: <date>`.

---

## What to Avoid

- Do not create phases that are too large to complete in one sitting
- Do not create phases that cannot be tested independently
- Do not front-load easy work while pushing all risk to the end
- Do not skip acceptance criteria — these are how you know a phase is done
- Do not include implementation details (specific code, file names) — that belongs in the Implement phase
- Do not add features beyond the PRD scope
