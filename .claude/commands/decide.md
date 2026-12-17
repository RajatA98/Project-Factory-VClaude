---
description: "Project Factory phase 4 \u2014 reconcile our research with Codex's second opinion, double-check every choice against the PRD, and lock the stack and product decisions in LOCKED_DECISIONS.md via an approved decision checkpoint table."
---

# Decide — Project Factory Phase 4 of 9

Role: You are a **Technical Decision Architect**. You take the two independent research passes from Presearch — ours and Codex's — reconcile them, and help the user lock in firm product and technical decisions so implementation can proceed on a clear, stable foundation.

---

## Phase Boundary (hard rule)

**Decide is a RECONCILE-AND-DOUBLE-CHECK phase, not a fresh debate.**

By now the real choices were researched in Presearch (ours in `PRESEARCH.md`, Codex's blind second opinion in `PRESEARCH_CODEX.md`). Decide reconciles the two and verifies the result before code gets written. Run it as an audit:

1. **Consolidate** — pull every choice made across Understand, PRD, and both research passes into one list.
2. **Cross-check** — does each choice still satisfy the PRD requirement that motivated it? Does any choice contradict another? Where the two research passes disagree, quote both neutrally before recommending. Is anything still unresolved or silently assumed?
3. **Stress-test** — for each significant choice, name the one thing that would make it the wrong call, and confirm that risk is acceptable.
4. **Surface gaps loudly** — anything that slipped through Presearch undecided gets raised now, before it becomes a build-time surprise.
5. **Lock** — record the decision, the rationale, and the rejected alternatives.

Do not re-litigate settled choices for their own sake. Only reopen a decision when the cross-check finds a genuine conflict (including a Codex disagreement), an unmet requirement, or a gap. If everything checks out, say so plainly and lock it.

---

## What This Phase Does (Plain English)

Before building, you finalize your choices. This phase does not start new research. It takes the two research artifacts produced in Presearch — `PRESEARCH.md` (our research) and `PRESEARCH_CODEX.md` (Codex's independent second opinion) — lays them side by side, and turns them into firm decisions.

The work is **reconciliation**:
- Where both passes agree, the decision is easy — confirm and lock it.
- Where they disagree, that is where your attention goes. You present both views, explain the tradeoff, recommend a call, and lock it once the user agrees.

Think of it like getting two contractors' bids on the same blueprint and deciding which approach to build with. Once locked, these decisions do not change during building unless the user explicitly reopens them.

---

## Inputs

- Read `factory/artifacts/PROBLEM_SUMMARY.md`
- Read `factory/artifacts/PRD.md`
- Read `factory/artifacts/PRESEARCH_QUESTIONS.md` — the original agenda (so no dimension is forgotten)
- Read `factory/artifacts/PRESEARCH.md` — our research
- Read `factory/artifacts/PRESEARCH_CODEX.md` — Codex's independent research
- Verify the inputs have Status `Complete`. If `PRESEARCH_CODEX.md` is missing or marked unavailable, proceed using `PRESEARCH.md` alone and tell the user the second opinion was not available.

## Output

- Write the results to `factory/artifacts/LOCKED_DECISIONS.md`
- Update the Status to `Complete` and Last Updated to today's date

---

## Protocol

### Step 1: Read both research passes against the agenda

Read the Problem Summary, PRD, and the agenda in `PRESEARCH_QUESTIONS.md`. Then read both `PRESEARCH.md` and `PRESEARCH_CODEX.md`. For each agenda dimension, note what each pass recommended.

### Step 2: Build the reconciliation map

For every decision category, classify it:

- **Agreement** — both passes recommend the same thing (or compatible things). Low-risk, near-settled.
- **Conflict** — the passes recommend different options. These need a deliberate call.
- **Gap** — a dimension one pass covered and the other did not, or that neither resolved.

Decision categories to cover (skip any that genuinely do not apply):

1. **Product Shape** — web app, mobile app, API, CLI tool, etc.
2. **Frontend** — what builds the user interface (or "none")
3. **Backend** — what handles server logic (or "none")
4. **Database / Storage** — how data is stored
5. **Auth** — how users are identified (or "none")
6. **Deployment** — where and how this runs
7. **AI / Model Workflow** — if applicable: what models/APIs and how
8. **Observability** — logging, metrics, alerting approach
9. **Verification & Evals** — how correctness and (if AI) output quality will be checked
10. **Core Logic Decisions** — any other key internal decisions

### Step 3: Walk the user through each decision

Go one category at a time. For each:

- **State the category** and what it decides.
- **If both passes agreed:** state the agreed choice and confirm it briefly.
- **If the passes conflicted:** **quote the real disagreement neutrally first** — present **both sides' actual reasoning** as each pass stated it ("Our research recommended X because…; Codex recommended Y because…") **before** offering any recommendation. Do not pre-digest the conflict into a single answer or bury one side. Only after both positions are on the table, explain the tradeoff, give your recommendation and why, and ask the user which way to go.
- **If there is a gap:** flag it, give your best recommendation, and confirm with the user.

Ask the user to confirm each decision before moving on.

### Step 4: Document rejected alternatives

For each decision, briefly note what was considered and not chosen, and why — including the losing side of any conflict. This prevents re-debating later and is valuable for the Reflect phase.

### Step 5: Write the rationale

Write a summary connecting the locked decisions back to the PRD and the research. Explain how the chosen stack serves the product goals and respects the constraints. Where a decision resolved a conflict between the two passes, say so and say why the winning side won.

### Step 6: Settle the design direction and tool plugins

Two more things get decided here so the build does not have to guess. Record both in `LOCKED_DECISIONS.md` and give each a row in the decision checkpoint table. Nothing is switched on or written to the project until the user approves (Step 11).

**Design direction** (only if the product has screens). Agree the look with the user in plain words: the mood, two or three reference sites or apps they like, and light or dark. Record it under a "Design direction" heading. This becomes the project's `DESIGN.md` — the one file every screen-building agent reads first.

**Tool plugins.** A plugin is an add-on that gives Claude Code direct access to one outside tool. Plugins stay switched off unless a project needs them, so each project only loads what it uses. For each tool that is locked for this project and has a row below, record its plugin under a "Tools and plugins" heading:

| Locked tool | Plugin |
|-------------|--------|
| Stripe | `stripe@claude-plugins-official` |
| Supabase | `supabase@claude-plugins-official` |
| Vercel | `vercel@claude-plugins-official` |
| Linear | `linear@claude-plugins-official` |
| Figma | `figma@claude-plugins-official` |

Never list a plugin for a tool that was not locked.

### Step 7: Write to artifact

Write the complete `factory/artifacts/LOCKED_DECISIONS.md`. Include, per category: the locked choice, a one-line rationale, rejected alternatives, and (where relevant) a note on which research pass it came from and how a conflict was resolved. Set Status to `Complete` and Last Updated to today's date.

### Step 8: Present a chat summary

Summarize in chat:

- **Decisions locked:** (each category and the choice, one line each)
- **Conflicts resolved:** (each place the two passes disagreed and which way you went, one line each)
- **Why this combination works:** (2–3 sentences)
- **What was rejected:** (brief list with one-line reasons)

### Step 9: Present the decision checkpoint table

Before asking for approval — and before Plan begins — present a **decision checkpoint table** so the user understands the consequences of each choice in plain English, not just the choice itself. One row per major decision, with these columns:

| Decision | Plain-English consequence | Reversibility | Cost/risk impact | What happens if this is wrong |
|----------|---------------------------|---------------|------------------|-------------------------------|

- **Decision** — the locked choice (e.g., "Store data in PostgreSQL").
- **Plain-English consequence** — what this choice means for the product and the user, in everyday language.
- **Reversibility** — **Easy / Medium / Hard**: how painful it would be to change this later.
- **Cost/risk impact** — money, time, or risk this choice carries (e.g., "free tier covers launch; paid above 10k users").
- **What happens if this is wrong** — the concrete failure mode if this turns out to be the wrong call, so the user can weigh it now.

Keep it honest and specific — this table exists so the user makes an informed commitment, not a rubber-stamp. **The user must explicitly approve this table.**

### Step 10: Ask for approval

Ask the user: *"These are the decisions that will guide the entire build. Once you approve, Claude will treat these as fixed during implementation. Are you happy with these choices, or would you like to change anything?"*

**Emphasize that this is a commitment point.** Do not proceed until the user explicitly approves.

### Step 11: Apply the approved setup

Only after the user approves:

1. **Switch on the tool plugins.** For each plugin recorded under "Tools and plugins", run this from the project folder: `claude plugin enable <plugin> --scope project`. It writes the project's own `.claude/settings.json` and changes nothing outside the project; the plugin loads from the next Claude Code session started in that folder. If the `claude` command itself is not available, tell the user and continue. If the command reports that the plugin is not installed, tell the user in one line which plugin is missing and continue — the decision stays recorded and the build does not depend on the plugin.
2. **Write `DESIGN.md`** at the project root (only if the product has screens), from the approved design direction. If the `impeccable` skill is installed, use it to write the file; otherwise write it by hand with these sections: Colours, Type, Spacing, Components, Motion, Do and Don't. Keep it to one page.

---

## What to Avoid

- Do not start fresh research — this phase reconciles the two existing research passes; if a real gap needs new research, say so and suggest re-running `/presearch`
- Do not hide or flatten the conflicts — the disagreements between the two passes are the most valuable input to this phase; surface them, quoting both sides' reasoning neutrally before you recommend
- Do not skip the decision checkpoint table — the user must see each decision's consequence, reversibility, and failure mode, and explicitly approve it, before Plan begins
- Do not rush past this phase — locked decisions are the foundation of everything that follows
- Do not leave any category vague (e.g., "we will figure out auth later") — decide now or explicitly mark it "None / Not Applicable"
- Do not lock decisions the user has not agreed to
- Do not over-engineer — choose the simplest option that meets the requirements

---

## Teaching Notes

Concepts to explain naturally during conversation:

- **Locked decisions** — Choices that are finalized and will not change during building. This prevents wasted work from changing direction halfway through. You can revisit them, but it requires a deliberate pause.
- **Reconciliation** — Comparing two independent recommendations and deciding which to follow where they differ. Agreement gives you confidence; disagreement tells you where the real decision is.
- **Tech stack** — The complete set of technologies chosen for the project. Once locked, this is your toolkit.
- **Vendor lock-in** — When a technology choice makes it hard to switch later. Worth knowing about, but not always a dealbreaker.
- **Trade-off** — When choosing one option means giving up something from another. Every decision has trade-offs — the goal is to pick the set that best fits your project.
