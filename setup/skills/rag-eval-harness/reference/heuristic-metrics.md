# Heuristic Metrics — Reference

One section per metric. Each section: definition, formula, what it catches, what it misses, golden-set requirement, anti-pattern, link to the runnable script.

---

## precision-at-k

**Definition:** Of the top-k documents retrieved for a query, what fraction were in the expected set?

**Formula:**

```
precision@k = |retrieved_top_k ∩ expected_docs| / k
```

Averaged across all queries in the golden set.

**What it catches:**
- Bad ranking — relevant docs exist but get drowned by distractors.
- Over-aggressive retrieval — k is too large, irrelevant docs pollute the result.

**What it misses:**
- Whether *all* the relevant docs were found. (That's recall.)
- Quality of the *ranking* within the top-k. (Use NDCG if order matters.)

**Golden-set requirement:** Each row needs `expected_doc_ids` populated with at least one document ID known to be relevant.

**Anti-pattern:** Reporting only precision@1 or only precision@10. Always report a range (k = 1, 3, 5, 10) so you see the shape of the retrieval curve.

**Script:** [scripts/precision_at_k.py](../scripts/precision_at_k.py)

---

## recall-at-k

**Definition:** Of all the documents the golden set marks as relevant for a query, what fraction made it into the top-k?

**Formula:**

```
recall@k = |retrieved_top_k ∩ expected_docs| / |expected_docs|
```

Averaged across queries.

**What it catches:**
- Items missing from the retrieved set entirely.
- Embedding-model mismatches where the right docs never surface.

**What it misses:**
- Ranking quality (covered by precision).
- Whether the user actually needed *all* expected docs — sometimes top-1 is enough.

**Golden-set requirement:** `expected_doc_ids` should list *every* relevant document, not just one. If only one is listed, recall@k collapses to a hit-rate metric.

**Anti-pattern:** Optimizing recall@k by setting k very high. Recall@∞ is 1.0 trivially — it tells you nothing.

**Script:** [scripts/recall_at_k.py](../scripts/recall_at_k.py)

---

## groundedness-heuristic

**Definition:** Does the generated answer contain claims (entities, numbers, named values) that cannot be traced back to any retrieved chunk?

**How it works:**
1. Extract entities and numerals from the generated answer using regex. Targets: capitalized multi-word phrases (proper nouns), bare numerals, percentages, dates, money amounts.
2. For each extracted item, search the retrieved chunks for the same string (case-insensitive substring match).
3. Items that don't appear in any chunk are the **ungrounded residue**.
4. Score = `(extracted_count - residue_count) / extracted_count` per query, averaged across the golden set.

**What it catches:**
- The worst hallucinations — invented company names, fabricated statistics, made-up dates.
- LLMs filling in plausible-but-wrong details when retrieval is sparse.

**What it misses:**
- Paraphrased restatements ("the company" instead of "Acme Corp") — the heuristic will flag "the company" as missing even if Acme Corp is in the chunk.
- Lowercase named entities (most product names, jargon).
- Logical contradictions where every individual fact is in the chunks but the conclusion is wrong.
- Subjective claims like "the most important factor."

**This is intentional.** Heuristic groundedness catches the cheap wins. The subjective and paraphrase-aware dimensions are exactly where LLM-judge (after the gate) earns its keep.

**Golden-set requirement:** None beyond what's already needed for precision/recall. Groundedness runs against the *generated answer*, not against expected docs.

**Anti-pattern:** Treating residue=0 as proof of no hallucinations. It just means no *extractable* hallucinations were found.

**Script:** [scripts/groundedness_heuristic.py](../scripts/groundedness_heuristic.py)

**Blind spots flagged in the script's header comment.** Document them in the user's eval results file so reviewers know what the score does and doesn't cover.

---

## latency

**Definition:** Wall-clock time from query submission to final answer, measured across the golden set.

**Metrics reported:**
- p50 (median) — typical user experience.
- p95 — what slow users see; the more important number for UX.
- p99 — tail latency; matters for SLA conversations.

**What it catches:**
- Slow retrieval (cold vector DB, unindexed metadata filters).
- Slow generation (oversized context windows, model too large).
- Network or rate-limit issues.

**What it misses:**
- Whether the answer was good. (That's the other three metrics.)

**Golden-set requirement:** The full set of queries — run them N times (default 5) and aggregate.

**Anti-pattern:** Reporting only the mean. Latency is right-skewed; mean is misleading.

**Script:** [scripts/latency_bench.py](../scripts/latency_bench.py)

---

## Reading the four numbers together

These four metrics interact:

- **High precision, low recall** → retrieval is conservative; might be missing items. Increase k or improve recall.
- **Low precision, high recall** → retrieval is noisy; too many distractors. Reduce k, add metadata filters.
- **Good precision/recall but bad groundedness** → retrieval works but the LLM is hallucinating despite context. Fix the prompt template or model.
- **All three good but bad latency** → optimize the pipeline; quality is there, speed isn't.

Look at all four. A single number lies; the shape tells the story.
