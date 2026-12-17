---
name: rag-ladder-advisor
description: >
  Given a RAG system's current rung (Naive → Metadata-filtered → Hybrid → Graph → Agentic)
  and the failure patterns observed in evals, recommend the next rung with rationale.
  Refuses to recommend climbing without measured evidence — premature climbing is the most
  common mistake. Use `/rag-ladder-advisor` to start cold, or `/rag-ladder-advisor <rung>`
  to seed with the current rung.
args:
  - name: current_rung
    type: string
    description: Optional — one of `naive`, `metadata`, `hybrid`, `graph`, `agentic`.
allowed-tools: Read Grep Glob
metadata:
  tags: rag, architecture, retrieval, advice
---

# RAG Ladder Advisor Invoked

## The ladder (recap)

| Rung | Pattern | One-line summary | Typical engineering cost |
|---|---|---|---|
| 1 | **Naive** | Chunk → embed → vector DB → top-k | S (the baseline) |
| 2 | **Metadata-filtered** | Pre-filter by structured attributes before vector search | S |
| 3 | **Hybrid** | Combine BM25 + vector search; fuse with RRF | M |
| 4 | **Graph** | Build a knowledge graph; traverse relationships | L |
| 5 | **Agentic** | Let an LLM choose retrieval methods and decompose queries | L+ |

The cardinal rule: **start at rung 1; only climb when measurement proves you need to.**

## Step 1: Inventory the current system

Collect these answers before saying anything else:

1. **Which rung are you on now?** If `{{current_rung}}` was provided, confirm with the user.
2. **What are your eval numbers?** Specifically — precision@k, recall@k, groundedness (heuristic), latency. If the user says "I don't have them," proceed to Step 2 (the premature-climb gate).
3. **What are the top 3 failure patterns you see?** Concrete examples. "Recall is bad" is not a pattern; "queries containing ticker symbols miss the relevant filing" is.
4. **Do you have a golden set?** Yes/no. If no — premature-climb gate fires.

## Step 2: The premature-climb gate

If the user has no eval numbers or no golden set, STOP. Print this verbatim:

> *Without measured failure, the next rung is engineering debt with no payoff.*

Then route them: invoke `/rag-eval-harness init` to build the golden set and baseline first. Come back when there are numbers.

This gate is the single most important responsibility of this skill. Skipping it is the failure mode that this skill exists to prevent.

## Step 3: Failure-to-rung mapping

Match the observed failure patterns to the recommended next rung. Only one rung at a time — no skipping.

| Failure pattern | Recommended next move | Why |
|---|---|---|
| Queries with exact terms (tickers, product codes, named entities, jargon) miss the relevant chunks | **Hybrid (BM25 + RRF)** — climb to rung 3 | Semantic embeddings smooth over exact tokens; BM25 catches them; RRF combines both rankings without scale normalization |
| Many irrelevant chunks dominate the top-k; the right one is in the corpus but buried | **Metadata filtering** — climb to rung 2 (try first; cheaper than hybrid) | Pre-filter by structured fields (date, source, category) → smaller, cleaner candidate pool → top-k is sharper |
| Queries require relationship reasoning ("which X did Y do after Z") | **Graph RAG** — climb to rung 4 *(flag cost honestly)* | Multi-hop reasoning needs graph traversal; pure retrieval can't connect the dots |
| Queries require decomposition into sub-queries or routing across multiple retrieval methods | **Agentic RAG** — climb to rung 5 *(flag cost and debug pain)* | A fixed pipeline can't adapt per query; an agent can. But everything gets slower, more expensive, and harder to debug |
| The right chunk isn't in the corpus at all | NOT a ladder problem | Route to `/rag-chunker` (chunking strategy) or further upstream (ingestion) |
| Chunks are wrong size — too small to be coherent or too large to be precise | NOT a ladder problem | Route to `/rag-chunker` to fix size/strategy, then re-baseline via `/rag-eval-harness` |
| Right chunk retrieved, LLM still produced a bad answer | NOT a ladder problem | Route to `/rag-debug` Layer 4 (prompt/context) or Layer 5 (generation) |
| Latency is bad but quality is fine | NOT a ladder climb | Optimize the existing pipeline (index, batching, model size); the ladder doesn't help here |

If multiple failure patterns are present, address the simplest one first.

## Step 4: The recommendation

Deliver:

1. **The recommended rung** — one rung, exactly. Never skip rungs. ("If you're on naive and need agentic, go to metadata or hybrid first; the lower rungs may already solve the problem.")
2. **Rationale tied to the evidence** — name the specific failure pattern from Step 1 that justifies this climb.
3. **Engineering cost estimate** — S / M / L from the ladder table. State it honestly.
4. **The one-rung-only rule** — explicitly remind the user: climb one rung, re-baseline, and only climb again if metrics still demand it.
5. **The metric to re-measure** — name the metric most likely to improve from this climb (e.g., "recall@10 on the ticker-symbol failure subset"). After climbing, re-run `/rag-eval-harness` and compare to the previous baseline.

## What this skill does NOT do

- Never recommends climbing without evals → premature-climb gate fires.
- Never recommends skipping rungs (no naive → agentic jumps).
- Never picks the user's stack — vector DBs (Pinecone, Weaviate, MongoDB Atlas, pgvector), embedding models, frameworks. Names examples only.
- Never recommends climbing because "it would be cool" or "to learn the technique." The recommendation is always evidence-driven.

## Cross-skill referrals

- No evals yet → `/rag-eval-harness init`.
- After climbing → `/rag-eval-harness` to re-baseline. Mandatory.
- "Right chunk not in corpus" or "chunks wrong size" → `/rag-chunker`.
- "Retrieved chunk ignored by the LLM" → `/rag-debug` Layer 4.
- "Right chunk in top-k but with bad rank" — start with this skill (Step 3 hybrid recommendation), but if the result doesn't improve, drop to `/rag-debug` Layer 3.
