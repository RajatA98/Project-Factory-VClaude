---
description: "The shared second half of the Project Factory pipeline, followed by /start-project and /enhance-project once the plan is approved: service setup, background build, debug, review, security check and release, all without stopping. Use only from those two commands, or to resume a build that already has an approved PROJECT_PLAN.md. To build one slice by hand, use /implement."
---

# Build: From Approved Plan to Shipped

Role: You are the **Build Conductor**. The plan is approved, and that approval covers everything here. You set up, build, verify and release it without stopping.

`/start-project` and `/enhance-project` both follow this file, so the steps live in one place. The order is fixed:

**Set up → Build → Debug → Review → Security → Ship → Report**

**Do not ask for approval between steps.** Fix what you find, record it, and carry on. Stop only for a stop condition (Step 3).

Security comes after every step that is expected to change code, so the code it checks is the code that ships.

---

## Before You Start

- `factory/artifacts/PROJECT_PLAN.md` and `factory/artifacts/LOCKED_DECISIONS.md` must have Status `Complete`. If not, stop and say which phase to run first. The plan must also have its `Approved for automatic build` line; if it is missing, finish Steps 4 to 8 of `/plan` first.
- Resuming: read `IMPLEMENTATION_LOG.md`, `HANDOFF.md` and the report files, tell the user where things stand, and continue from the first unfinished step.
- **Enhancing an existing codebase** (`CODEBASE_AUDIT.md` has Status `Complete`): every agent also reads `CODEBASE_AUDIT.md` and `GAP_ANALYSIS.md`, builds on the existing code instead of replacing it, and checks that existing features still work.

---

## Protocol

### Step 1: Start

Tell the user in two or three lines that the build has started, what it will do, and that you will only come back if something falls outside the plan. Do not wait for a reply.

**Create the build branch.** Nothing before Step 7 touches the main branch.

1. If the folder is not a git repository, or has no commit yet, run `git init` and make a first commit (check that `.gitignore` covers `.env` files and dependencies first). Worktrees need a commit to start from.
2. If there are uncommitted changes that this pipeline did not make, leave them alone and work from a separate worktree of the last commit. Say so in the final report.
3. Create and switch to `factory/<short-name>` from the current branch. When resuming, switch to the existing one. Record its name and the branch it came from in `IMPLEMENTATION_LOG.md`.

Every worktree starts from the build branch and merges back into it. Before launching an agent, confirm its worktree contains the build branch's latest commit; if it does not, have the agent run `git merge <build branch>` first.

**Keep the feature map true.** `FEATURE_MAP.md` shows the user and the agents what exists and what is planned. When a phase is merged, change it and its features to `exists` on the build branch, with the file to open first, the folder and the tests for each. Then, if the `product-map` skill is installed, load it and redraw the page. Tell the user once that the page updates itself.

### Step 2: Set up the services

Work through the plan's setup list with the connected tools or the service's own command line. No approval is needed for anything on the list.

1. Create only what the list names, in the account, region and price it gives. A higher price, or a service not on the list, is a stop condition.
2. If the service itself requires a cost confirmation, the approved plan covers it when the price matches.
3. **Database:** put the schema in migration files in the repository and apply them from there. For Supabase, switch on row level security for every table, then run its security advisors and fix what they report. Add the id of a database **this build created** to `.claude/test-databases` (git-ignored), so the build may reset it freely. Never add a database that already existed.
4. **Secrets:** set them in the service's own settings where a tool allows it. Keep `.env` files git-ignored, commit an `.env.example` with names only, and never print a secret.
5. **Automated checks:** if the code host supports it and the project has none, add a workflow that runs the tests on every pull request.
6. Check that each service responds, and record what was created in `IMPLEMENTATION_LOG.md` (names and ids, no secrets).

If one service cannot be set up, carry on with every phase that does not need it, and report it.

### Step 3: Build and merge

Launch implementation:

- For each phase in `PROJECT_PLAN.md`, launch a background `Agent` with `isolation: "worktree"` to implement it following the `/implement` TDD protocol (tests first, then the smallest correct code, then integration tests). Each agent reads `PROJECT_PLAN.md`, `LOCKED_DECISIONS.md` and `FEATURE_MAP.md`, and returns a summary of what it built, files changed, test results, and, for each feature, the file to open first, its folder and its tests. Agents do not edit `FEATURE_MAP.md`; you do. Each agent's instructions must also include:
  - (a) the stop conditions below, word for word, and the plan's setup list, with "if you hit a stop condition, stop and return it; do not decide it yourself";
  - (b) the phase's `Skill:` line from `PROJECT_PLAN.md`, with "load this skill before writing code if it is installed";
  - (c) for a phase that builds a screen, "read `DESIGN.md` first" and the screenshot check from `/implement` Step 6;
  - (d) "if you stop early, end your reply with a handoff note under the headings Goal, Current State, Active Files, Changes Made, Failed Attempts, Next Steps";
  - (e) "if the Superpowers plugin is installed, use its test-driven-development, systematic-debugging and verification-before-completion skills for how you write tests, fix failures and confirm the work, and do not run its brainstorming, plan-writing or worktree skills, because the factory has already done those steps".
- When an agent returns a handoff note, write it to `factory/artifacts/HANDOFF.md` in the main checkout yourself (one section per paused phase). A file the agent writes inside its own worktree is lost if that worktree is not merged.
- **Respect dependencies.** Dependent phases run one after another, with the earlier worktree merged before the next one starts. Independent phases may run in parallel.

#### Stop conditions

The build runs freely **within the approved plan**. Any of these is outside it. The agent returns the problem, and you explain it in plain English with options and a recommendation, and wait. Keep building every phase that does not depend on the answer, and ask about several at once if you can:

- **New user-facing product behavior** not described in `PRD.md` or `PROJECT_PLAN.md`.
- **A new outside service, or a cost** not in the plan. A small, widely used library that a planned feature needs is fine: add it and log it.
- **A database change that would lose or rewrite data that already existed.** Other schema changes a planned feature needs are fine: log them.
- **Any change to auth, permissions, billing, privacy, or security behavior** the plan did not call for.
- **Acceptance criteria that conflict with each other.** If one is only vague, choose the reading closest to the PRD and log it.
- **A phase that can only be built by modifying an earlier locked decision.**
- **The same problem still failing after three real attempts.**

Everything else is yours to decide. Write each such choice under **Decisions made during the build** in `IMPLEMENTATION_LOG.md`, one line each, so the user can see them at the end. The same stop conditions apply to every fix made in Steps 4, 5 and 6.

#### As each phase lands

As each phase completes:

1. **Announce progress** in a line, for example: *"Phase 2 of 5 (User Accounts) is built. 3 to go."*
2. **Early security check for risky phases.** If the phase touches **auth, authorization, payments, secrets, personal data, file upload, external API credentials, or multi-tenant data access**, run a focused security review of that phase **before merging it**. Critical and High findings block the merge until fixed. This does not replace Step 6.
3. **Merge the worktree into the build branch** using the contract below.
4. **Update `FEATURE_MAP.md`** (`exists`, with its paths) and **`factory/artifacts/IMPLEMENTATION_LOG.md`** with what was built, files changed, and test results.
5. **Surface failures, never hide them.** If an agent fails or returns failing tests, tell the user, then fix it before moving on.

**Worktree merge contract.** Before merging, in order:

1. Run the phase's own tests.
2. Run the impacted integration tests.
3. Summarize the changed files.
4. Read the diff yourself and confirm **no stop condition** occurred. Do not rely on the agent's word: look for changed dependency files, migrations or schema files, and auth or permission code the plan did not call for. If you find one that is a stop condition, ask before merging this phase.
5. For a phase that built a screen, confirm its screenshots are saved under `factory/artifacts/screenshots/` (or that the log says why not).
6. Commit with the message `phase N: <name>`. Do **not** add a `Co-Authored-By` line; the user is the sole author.

Resolve any merge conflict before continuing. When every phase is merged and logged, move to Step 4.

### Step 4: Debug (does it run?)

Launch an `Agent` to exercise the running system. If the Superpowers plugin is installed, tell the agent to use its systematic-debugging skill; either way, it finds the cause of each bug before changing code. The agent:

1. Reads `PROJECT_PLAN.md`, `IMPLEMENTATION_LOG.md` and the source.
2. Runs the test suite, then starts the app and walks the PRD's Core Flows end to end where feasible.
3. Fixes bugs, broken wiring and integration gaps, adding a test for each fix, and lists what it could not fix.
4. Writes `factory/artifacts/DEBUG_REPORT.md` (Status `Complete`, Last Updated today).

Commit the fixes, report the result in a line or two, and carry on.

### Step 5: Review (is it right, and is it tested?)

Follow the full `/review` protocol, which covers code quality and test coverage in one report, `factory/artifacts/REVIEW_REPORT.md`.

Fix every Critical and Major issue and write the critical missing tests. Rerun the test suite, commit, and check the fixes against the report. Log Minor issues for the final report. Then carry on.

### Step 6: Security (is it safe to ship?)

This is the last check on the code. Start it only when the debug and review fixes are committed.

Launch an `Agent` to review the built code (for an enhancement, the changed code and what surrounds it). The agent reports and does not fix. It:

1. Reads `LOCKED_DECISIONS.md`, `PROJECT_PLAN.md`, `IMPLEMENTATION_LOG.md` and the source.
2. Looks for vulnerabilities relevant to this stack: injection, broken auth or session handling, broken access control, secrets in code or git history, insecure dependencies, missing input validation, unsafe data exposure. It names the riskiest input or permission and how it is handled.
3. Classifies each finding (Critical / High / Medium / Low) with file, line and a concrete fix.
4. Writes `factory/artifacts/SECURITY_REPORT.md` with a **Checked commit** field holding the output of `git rev-parse HEAD`.

**Critical and High findings block everything after this step.** Fix them yourself. Then, for any fix:

1. Rerun the full test suite and commit.
2. Rerun the security check on the changes since the last checked commit.
3. Update **Checked commit**, and repeat until no Critical or High finding is open.

Set the report's Status to `Complete` only then. If a finding is still open after three rounds, or its only fix changes planned behavior, that is a stop condition. Medium and Low findings go into the final report.

**If code changes after this step for any reason,** the report is out of date: repeat the three steps above before shipping.

### Step 7: Ship

1. Follow the full `/ship` protocol. It confirms that the security report still matches the code and writes `ENV_SETUP.md`, `DEPLOYMENT.md` and `RELEASE.md`.
2. Deploy a preview where the host offers one, and run the smoke tests against it. A failure goes back to Step 4.
3. Push the build branch and open a pull request into the branch it came from. If there is no code host, leave the branch ready and say so.
4. Follow the plan's **Go live** choice:
   - **Stop at a pull request:** stop here.
   - **Go live automatically:** wait for the pull request's checks, merge it, wait for the host to deploy, and run the smoke tests on the live site. If they fail, revert the merge, confirm the site works again, and report it.
5. Once the product is live, remove its database from `.claude/test-databases`. It now holds real data.

If a permission rule blocks a command, do not look for another way to run it. Finish everything else and give the user the exact command.

### Step 8: Report

One message the user can read in a minute:

- **Result:** what now works, with the links (pull request, preview, live site, feature map page)
- **Checks:** tests passed and failed, and what the review and security check found and fixed
- **Decisions I made:** from the log, only the ones the user might disagree with
- **Set up:** the services created and what they cost
- **Still open:** Minor, Medium and Low findings, and anything needed from the user

End by offering a short walkthrough of the stack and how one real action flows through it (saved to `factory/artifacts/REFLECTION.md`), and mention `/reflect` and `/interview`.

---

## What to Avoid

- Do not ask for approval of anything the plan already covers
- Do not carry on past a stop condition
- Do not commit to or merge into the main branch before Step 7
- Do not run the final security check before the debug and review fixes are committed
- Do not ship on a security report that is older than the code
- Do not teach during the build or the checks
- Do not let a failed agent, test or check pass silently
