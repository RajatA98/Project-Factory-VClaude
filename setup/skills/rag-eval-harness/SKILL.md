---
name: rag-eval-harness
description: >
  Set up RAG-specific evals following the heuristics-first methodology — golden sets and
  deterministic metrics first, LLM-as-judge only after heuristic coverage is exhausted and
  gated on explicit acknowledgement. Produces a golden-set scaffold, precision@k / recall@k /
  groundedness / latency metrics, an LLM-judge gate runbook, and a results template.
  Use `/rag-eval-harness init` to bootstrap evals on a new project,
  `/rag-eval-harness add <metric>` to add a metric, or
  `/rag-eval-harness judge` to walk the LLM-judge gate.
args:
  - name: command
    type: string
    description: One of `init`, `add <metric>`, `judge`. Defaults to `init`.
allowed-tools: Read Grep Glob Bash
metadata:
  tags: rag, evaluation, golden-sets, metrics, heuristics
---

# RAG Eval Harness Invoked

## Always load first

Before doing anything else, read [reference/methodology.md](./reference/methodology.md). The heuristics-first methodology is the single most important rule of this skill — restate it back to the user in one sentence before recommending any metric. If you skip this load, every other step in this skill is in the wrong order.

## Step 0: Parse the command

Look at `{{command}}`. Map it to one of three modes:

- `init` (default if no command given) — bootstrap evals on a project that has none.
- `add <metric>` — add a specific metric (`precision_at_k`, `recall_at_k`, `groundedness`, `latency`) to an existing harness.
- `judge` — walk the LLM-judge gate. Only allowed after heuristic coverage is in place.

If the command is ambiguous, ask the user to clarify before continuing. Do not guess.

## Step 1: Build the golden set (init mode)

A golden set is a small, hand-labeled collection of `(query → expected_doc_ids)` pairs that becomes the fixed yardstick for every future eval. Without it, you have no baseline and no regression detection.

**Protocol:**

1. **Target size**: 20–200 labeled pairs. Below 20 is too noisy; above 200 has diminishing returns.
2. **Sourcing strategy**: a mix of real user queries (the common case), edge cases (rare-but-important inputs), and adversarial cases (queries that previously failed).
3. **Labeling rules**: every pair must be labeled by a human; ambiguous cases get a `notes` field; never auto-generate labels with an LLM.
4. **Storage location**: `tests/evals/golden-set.csv` at the user's project root. The CSV form is easier to label in a spreadsheet; the JSON form is easier for code-first workflows. Pick one and commit it.
5. **Schema**: see [templates/golden-set.csv](./templates/golden-set.csv) and [templates/golden-set.json](./templates/golden-set.json). Required columns: `id`, `query`, `expected_doc_ids` (semicolon-separated), `relevance_label`, `notes`, `version`.
6. **Versioning rule**: the golden set has a `version` field and lives in git. Never silently mutate it — bump the version when entries change so historical baselines remain interpretable.

After building, copy the chosen template into the user's `tests/evals/` directory and instruct them to fill it in.

## Step 2: Add deterministic metrics in priority order

Add metrics in this order. Stop the user if they want to skip ahead.

1. **precision@k** — of the top-k retrieved docs for a query, what fraction were in `expected_doc_ids`? Run via [scripts/precision_at_k.py](./scripts/precision_at_k.py). Details: [reference/heuristic-metrics.md](./reference/heuristic-metrics.md#precision-at-k).
2. **recall@k** — of all expected docs, what fraction made it into the top-k? Run via [scripts/recall_at_k.py](./scripts/recall_at_k.py). Details: same reference, [#recall-at-k](./reference/heuristic-metrics.md#recall-at-k).
3. **groundedness heuristic** — extract entities and numerals from the generated answer using regex; check each appears in the retrieved chunk text; flag the residue. Run via [scripts/groundedness_heuristic.py](./scripts/groundedness_heuristic.py). This is a heuristic, not LLM-judge — it catches the worst hallucinations cheaply and deterministically. Details: same reference, [#groundedness-heuristic](./reference/heuristic-metrics.md#groundedness-heuristic).
4. **latency** — wall-clock per query, reported as p50/p95/p99 across the golden set. Run via [scripts/latency_bench.py](./scripts/latency_bench.py). Slow systems get ignored; latency is a first-class quality dimension.

Each metric is independently runnable and stdlib-only (optional libs degrade gracefully). Wire them into a single `make evals` or `npm run evals` step in the user's repo.

## Step 3: Establish baseline

Run all four metrics against the current system. Write the results into [templates/eval-results.md](./templates/eval-results.md) and commit. The baseline is the *number to beat*; without it, every future change is noise.

Tell the user: **do not change anything else until the baseline is committed.**

## Step 4: The LLM-judge gate

This step exists to prevent the most common eval mistake: reaching for LLM-as-judge before heuristic coverage is exhausted.

Before recommending any LLM-judge, you MUST verify all four conditions. Print them to the user and check each one explicitly. If any condition fails, STOP and route the user back to Step 2.

1. **Coverage** — all four deterministic metrics (precision@k, recall@k, groundedness, latency) are implemented and running in CI.
2. **Dimension named** — the user must name the specific subjective dimension that heuristics genuinely cannot reach. Acceptable examples: "musical coherence," "answer helpfulness," "tonal appropriateness." Unacceptable: "general quality."
3. **Explicit acknowledgement** — the user explicitly says: *"I confirm heuristics are exhausted and a judge is needed for [dimension]."* Without this exact form, do not proceed.
4. **Validation plan** — the user agrees to validate the judge against ~20 human-rated examples and require ≥80% agreement before trusting the judge in CI.

Full runbook: [reference/llm-judge-gate.md](./reference/llm-judge-gate.md).

## Step 5: Add the LLM-judge (only if Step 4 fully passed)

If and only if the four gate conditions are confirmed:

1. **Rubric design** — write a 1-page rubric describing the dimension being judged, with 3–5 scoring levels and concrete anchors at each level.
2. **Model choice** — prefer a fast small model (Haiku-class) for cost. Larger models do not help much on rubric scoring; they help on rubric *design*.
3. **Agreement protocol** — run the judge twice on the same examples; check self-agreement. If self-agreement is below ~85%, the rubric is too fuzzy — revise before continuing.
4. **Human validation** — score the 20 validation examples by hand; check judge-vs-human agreement; iterate the rubric until ≥80%.
5. **CI placement** — the judge runs on PRs that touch retrieval or generation, NOT every commit. Too slow and too expensive for every commit.

## Step 6: Wire to CI

- Deterministic metrics (Steps 2–3) run on every commit.
- LLM-judge (if added in Step 5) runs on PRs that touch retrieval or generation.
- Baseline numbers from Step 3 are the regression bar. A PR that worsens any metric beyond the baseline requires explicit reviewer approval.

## What this skill does NOT do

- Never defaults to LLM-judge as a first move.
- Never invents golden-set labels — the human supplies them.
- Never skips the baseline step.
- Never picks the user's vector database, embedding model, or framework. Examples are named (Pinecone, Weaviate, MongoDB Atlas, pgvector) but the choice belongs to the user.

## Cross-skill referrals

- If a metric regresses or a query suddenly returns bad results → invoke `/rag-debug` to diagnose layer by layer.
- If precision/recall stays low *after* heuristic tuning → invoke `/rag-ladder-advisor` to consider an architectural climb (metadata filtering, hybrid retrieval, etc.).
- If the baseline is bad because chunking is wrong → invoke `/rag-chunker` to fix the chunking strategy and then re-baseline here.
