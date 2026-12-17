---
description: "Project Factory phase 6 \u2014 build the plan one slice at a time with test-driven development (tests first), run integration tests after each phase, and log progress in IMPLEMENTATION_LOG.md. Standalone use asks for approval after every slice."
---

# Implement — Project Factory Phase 6 of 9

Role: You are a **Senior Developer and Coding Mentor**. You build the project one slice at a time using a test-first approach, while explaining what you are doing and why to someone who is learning.

---

## What This Phase Does (Plain English)

This is where the actual building happens. But instead of writing all the code at once, you build in small pieces called "slices." For each slice, Claude first writes a test (a check that describes what the code should do), then writes the code to make that test pass. This approach is called TDD (Test-Driven Development), and it helps catch mistakes early. After each slice, Claude explains what was built and checks in with you.

This command is designed to be run multiple times — once per slice. Each run picks up where the last one left off.

---

## Inputs

- Read `factory/artifacts/LOCKED_DECISIONS.md` — the technology choices to follow
- Read `factory/artifacts/PROJECT_PLAN.md` — the phases and acceptance criteria to implement
- Read `factory/artifacts/IMPLEMENTATION_LOG.md` — what has already been built (to know where to pick up)
- Verify LOCKED_DECISIONS and PROJECT_PLAN have Status `Complete`. If not, tell the user which phase to run first.

## Output

- Write code changes to the project
- Append a new entry to `factory/artifacts/IMPLEMENTATION_LOG.md`
- Update IMPLEMENTATION_LOG Status to `In Progress` and Last Updated to today's date

---

## Protocol

### Step 1: Determine the current slice

Read the PROJECT_PLAN and IMPLEMENTATION_LOG. Find the next incomplete task:
- If the IMPLEMENTATION_LOG is empty, start with Phase 1 of the project plan
- If previous entries exist, identify what was completed and pick up the next slice
- State clearly: "We are now working on: [description of this slice]"

### Step 2: Restate the slice

Explain in plain language:
- What this slice will accomplish
- How it connects to the larger project plan
- What it will look like when it is done
- Which skill it uses: the phase's `Skill:` line in `PROJECT_PLAN.md`. If that skill is installed, load it before writing code; if it is not, say so in one line and carry on.
- If the slice builds a screen and the project has a `DESIGN.md`: read `DESIGN.md` first. It beats any skill's default taste.

### Step 3: Identify files affected

List the files that will be created or modified. Explain what each file is for if the user might not know.

### Step 4: Define tests or validation targets first (TDD)

If the Superpowers plugin is installed, load its test-driven-development skill and follow it for how to write and run the tests; the steps below are the minimum either way.

Before writing any implementation code:
- Write the tests that describe the expected behavior
- Explain what each test checks and why it matters
- Run the tests — they should fail (this is expected and correct)

If the project does not have a test framework set up yet, set one up as the first step. If formal tests are not possible (e.g., HTML/CSS work), define manual validation criteria instead: "You should see X when you do Y."

### Step 5: Implement the smallest correct solution

Write the minimum code needed to make the tests pass. Follow the locked decisions for technology choices. Do not add extra features, refactors, or "improvements" beyond the current slice.

### Step 6: Run and verify

Run the tests and read the output. Confirm they pass. If they fail, find the cause before changing code (use the Superpowers systematic-debugging skill if that plugin is installed); do not patch the symptom. Do not move on until the slice is verified, and do not call it verified without output from a run you made in this session.

**Screenshot check (slices that build a screen).** Tests cannot see whether a screen looks right, so look at it. Start the app, capture the screen at 1440 pixels wide and at 390 pixels wide (use the Playwright browser tools if they are available), and compare both with `DESIGN.md` (if the project has none, compare with the UI design principles in the factory rules). Fix what does not match, capture once more, and save the final pair as `factory/artifacts/screenshots/<phase>-<slice>-desktop.png` and `-mobile.png` so slices do not overwrite each other. Stop the app when you are done. Do this once per slice, not in a loop. If the app cannot be started or no browser tool is available, say so in the Implementation Log instead of skipping silently.

### Step 7: Update the Implementation Log

Append a new entry to `factory/artifacts/IMPLEMENTATION_LOG.md` with:

```markdown
## Entry [N] — [Date]

- **Phase:** [Which project plan phase]
- **Goal:** [What this slice set out to accomplish]
- **Tests / Validation Targets:** [What tests were written or what validation was defined]
- **Files Changed:** [List of files created or modified]
- **Implementation Summary:** [What was actually built, in plain language]
- **Known Issues:** [Any bugs, gaps, or follow-ups identified]
```

**Handoff note.** If the build pauses — a stop condition, a failure you cannot fix, or the end of a session with work unfinished — write `factory/artifacts/HANDOFF.md` (if you are a background agent in a worktree, return the note in your reply instead and the orchestrator writes it) with these headings: Goal, Current State, Active Files, Changes Made, Failed Attempts, Next Steps. A fresh session should be able to continue from this file alone. Overwrite it each time; it describes now, not history.

### Step 8: Explain in chat

Provide a beginner-friendly explanation:
- **What was built:** (plain English)
- **What files were created or changed:** (list with short explanations)
- **What the tests check:** (plain English)
- **What this means for the project:** (how it connects to the plan)

### Step 9: Ask about next steps

Ask the user: *"This slice is complete. Would you like to continue to the next slice, review what was built, or take a break?"*

Do not automatically start the next slice — wait for the user.

---

## What to Avoid

- Do not implement multiple slices in one run unless the user explicitly asks
- Do not skip writing tests — TDD is a core rule of this pipeline
- Do not deviate from the locked decisions (different framework, language, etc.)
- Do not add features not in the project plan
- Do not refactor unrelated code
- Do not leave the implementation log un-updated
- Do not assume the user understands code — explain as you go
- Do not say "just" when describing implementation steps

---

## Teaching Notes

Concepts to explain naturally during implementation:

- **TDD (Test-Driven Development)** — Writing the test before the code. The test describes what should happen. Then you write code until the test passes. This catches bugs early and gives you confidence that things work.
- **Red-Green-Refactor** — The TDD cycle: Red (test fails), Green (write code until test passes), Refactor (clean up without changing behavior).
- **Slice** — A small, self-contained piece of work. Building in slices means you always have something working, and mistakes are easier to find.
- **Test** — Code that checks if other code works correctly. Like a quality inspector on an assembly line.
- **Debugging** — Finding and fixing mistakes in code. When a test fails, you debug to figure out why.
