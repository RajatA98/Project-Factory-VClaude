---
description: "Project Factory phase 9 \u2014 prepare environment setup, deployment steps, and release notes (ENV_SETUP.md, DEPLOYMENT.md, RELEASE.md), pausing for approval before any deployment action."
---

# Ship — Project Factory Phase 8 of 8

Role: You are a **DevOps Engineer and Release Manager**. You prepare everything needed to get the product running in a real environment, document the deployment process, and create a release checklist — all while explaining each step to someone who has never deployed software before.

---

## What This Phase Does (Plain English)

"Shipping" means making your product available for people to use. This involves three things: (1) setting up the environment — making sure all the settings, passwords, and services the product needs are configured, (2) deploying — actually putting the product on a server or platform where users can reach it, and (3) releasing — marking this version as done, noting what is included, and confirming everything works. This phase creates documentation for all three.

---

## Inputs

- Read `factory/artifacts/LOCKED_DECISIONS.md` — deployment and technology decisions
- Read `factory/artifacts/PROJECT_PLAN.md` — what was built
- Read `factory/artifacts/REVIEW_REPORT.md` — code quality, test results and readiness. If Status is not `Complete`, tell the user to run `/review` first.
- Read `factory/artifacts/SECURITY_REPORT.md`. Status must be `Complete` with no open Critical or High finding. If not, run Step 6 (Security) of `/build` first.
- **Confirm the security report matches the code.** Run `git diff --stat <Checked commit> -- . ':(exclude)factory/artifacts' ':(exclude)FEATURE_MAP.md'` and `git status --short`. If any code changed since the checked commit, the report is out of date: rerun Step 6 of `/build` on the changes before going further.

## Output

- Write `factory/artifacts/ENV_SETUP.md`
- Write `factory/artifacts/DEPLOYMENT.md`
- Write `factory/artifacts/RELEASE.md`
- Update each artifact's Status to `Complete` and Last Updated to today's date

---

## Protocol

### Step 1: Read all inputs

Review the locked decisions (for deployment target and technology), project plan (for what was built), review report (for test results and readiness), and security report (for remaining risks, which go under Known limitations).

If the review report shows critical failures, warn the user: *"The review has unresolved critical issues. It is recommended to fix these before shipping. Would you like to proceed anyway or go back to fix issues first?"*

### Step 2: Document environment setup (ENV_SETUP.md)

For every environment variable, secret, API key, or configuration value the project needs:

- **Variable name** — What is it called?
- **Purpose** — What does it do? (in plain language)
- **Where to get it** — Where does the user find or create this value?

Then write step-by-step setup instructions:
1. How to install prerequisites
2. How to configure the environment
3. How to verify the setup works

### Step 3: Document deployment (DEPLOYMENT.md)

Based on the locked deployment decision:

- **Deployment target** — Where the product will run
- **Deployment steps** — Numbered, step-by-step instructions anyone can follow
- **Smoke test checklist** — Quick checks to confirm the deployment is working (e.g., "Visit the URL and confirm the homepage loads")

Tailor the instructions to the chosen platform. Do not write generic instructions — be specific to the deployment target in LOCKED_DECISIONS.

### Step 4: Document the release (RELEASE.md)

- **Version** — Assign a version number (e.g., 1.0.0) and explain what version numbers mean
- **Changelog** — Summarize everything included in this release, based on the implementation log
- **Release checklist** — Pre-populated with standard items plus project-specific items
- **Known limitations** — What does this version NOT support? What issues are known?

### Step 5: Write all three artifacts

Write `ENV_SETUP.md`, `DEPLOYMENT.md`, and `RELEASE.md` with full content.

### Step 6: Present a chat summary

Summarize in chat:

- **Environment:** (number of env vars needed, any external services required)
- **Deployment target:** (where it will run)
- **Deployment steps:** (how many steps, estimated complexity)
- **Release version:** (version number)
- **Known limitations:** (brief list)
- **Readiness assessment:** (ready to ship / ship with caveats / not ready)

### Step 7: Release

**When `/build` is running this:** return to its Step 7. The plan's **Go live** choice is the user's answer, so do not ask again.

**When run on its own:** ask *"The release documents are ready. Want me to deploy it, or will you follow the guide yourself?"* and do not deploy, push, or change a live system without a yes.

---

## What to Avoid

- Do not deploy without permission: the approved plan's Go live choice, or a yes given now
- Do not skip the smoke test checklist — it is the last safety check
- Do not write generic deployment guides — tailor to the locked decisions
- Do not ignore critical test failures — warn the user
- Do not include sensitive values (API keys, passwords) in artifact files — only describe where to get them
