---
name: rag-debug
description: >
  Diagnose why a RAG system is returning bad results. Walks the 5 failure layers in order —
  ingestion, retrieval, ranking, prompt/context, generation — and stops at the first layer
  where evidence is bad. Use when retrieval looks wrong, when the LLM answers correctly but
  cites the wrong chunks, or when answers contradict the corpus. Run `/rag-debug` to start
  cold, or `/rag-debug <symptom>` to seed with a one-line description.
args:
  - name: symptom
    type: string
    description: Optional one-line symptom to seed the diagnosis (e.g., "low recall on ticker queries").
allowed-tools: Read Grep Glob Bash
metadata:
  tags: rag, debugging, retrieval, diagnostics
---

# RAG Debug Invoked

## Always load first

Read [reference/diagnostic-checklist.md](./reference/diagnostic-checklist.md) — it is the flat, copy-pasteable version of the 5-layer protocol with the specific commands and inspections for each layer. You will reference it throughout this skill.

## Step 1: Framing questions

If a symptom was passed in (`{{symptom}}`), restate it back to the user and confirm.

Either way, collect these three answers before doing anything else:

1. **What was the query that produced the bad result?** Exact text.
2. **What would "good" look like for this query?** The expected answer or the chunk ID(s) the user believes should have been retrieved.
3. **What did the system actually return?** The actual top-k retrieved chunk IDs and the generated answer.

Without all three, you cannot diagnose. Ask for whichever is missing. Do not guess.

## Step 2: The contract

You will walk five layers in order. Each layer has a binary exit: **evidence good** (advance to the next layer) or **evidence bad** (stop, recommend a fix). Do not skip ahead. Do not blame the LLM until layers 1–4 have all cleared.

```
Layer 1 — Ingestion       (is the right chunk even in the corpus?)
Layer 2 — Retrieval       (can the right chunk be retrieved at all?)
Layer 3 — Ranking         (does the right chunk make top-k?)
Layer 4 — Prompt / context (did the chunk actually reach the LLM in the prompt?)
Layer 5 — Generation      (the LLM had it but ignored or misused it)
```

## Layer 1 — Ingestion: is the right chunk in the corpus?

The question: does the document or chunk the user *expected* to be retrieved actually exist in the indexed corpus at all?

**Diagnostic actions:**

1. **Grep the raw source.** Search the user's raw document directory for an expected keyword or phrase. If the keyword is absent in the raw source, the bug is upstream — the document is missing entirely.
2. **Inspect the chunking output.** If the user can show you the chunked corpus (a JSON file, a database table, a pickle), grep that for the same keyword. If present in raw but absent in chunks, **chunking dropped or split it**.
3. **Count chunks per source document.** A source document that produced 0 or 1 chunks when it should have produced many is a chunking failure.

**Exit criteria:**
- Found in raw and chunks → advance to Layer 2.
- Found in raw, missing in chunks → STOP. The bug is in chunking. Recommend running `/rag-chunker` to fix the strategy.
- Missing in raw entirely → STOP. The bug is in ingestion. The document was never indexed.

## Layer 2 — Retrieval: can the chunk be retrieved at all?

The question: assuming the chunk is in the corpus, can the retrieval system reach it for a related query?

**Diagnostic actions:**

1. **Query by ID.** Most vector DBs let you fetch a document by ID. Confirm the chunk is present in the index with the expected text and metadata.
2. **Cosine-check.** Embed the query and the expected chunk with the same model used at index time. Compute their cosine similarity directly. If the similarity is low (< ~0.3 for most modern embedding models), the embedding model is failing to bridge the query and the chunk — even though both exist.
3. **Embedding-model mismatch.** Verify that the query is being embedded with the **same model** as the documents. A query embedded with `text-embedding-3-small` cannot retrieve docs embedded with `text-embedding-3-large` — they're in different vector spaces.

**Exit criteria:**
- Chunk in index, similarity to query ≥ ~0.5, models match → advance to Layer 3.
- Chunk in index but similarity is low → STOP. The embedding model can't bridge the query–doc gap; either rephrase the query (UX layer), upgrade the embedding model, or fall back to keyword retrieval. Consider `/rag-ladder-advisor` to move to hybrid (BM25 + RRF).
- Models mismatched → STOP. Fix the mismatch and re-index.

## Layer 3 — Ranking: does the chunk make top-k?

The question: assuming retrieval can find the chunk, is it ranked high enough to appear in the top-k results actually used?

**Diagnostic actions:**

1. **Increase k temporarily.** Run the query with k = 50 or 100. If the chunk appears at rank 12 with k=10, this is a ranking problem, not a retrieval one.
2. **Inspect the distractors.** Look at the chunks ranked above the expected one. Are they semantically similar but factually irrelevant? That's a classic embedding limitation that hybrid search (BM25 + RRF) typically fixes.
3. **Check for metadata filter opportunities.** Could a structured filter (date range, source, category) have eliminated the distractors before ranking? If yes, metadata filtering is the cheap next move.

**Exit criteria:**
- Chunk ranks within current k → advance to Layer 4.
- Chunk appears at higher k but not in current k → STOP. Either increase k, add metadata filtering, or move to hybrid. Consider `/rag-ladder-advisor`.

## Layer 4 — Prompt / context-position: did the chunk reach the LLM?

The question: assuming the chunk was retrieved and ranked, was it actually placed in the final prompt sent to the LLM — and in a usable position?

**Diagnostic actions:**

1. **Print the actual final prompt.** Not the template — the realized prompt with chunks substituted. Confirm the expected chunk text is literally present.
2. **Check context position.** LLMs are subject to the "lost in the middle" effect — they pay less attention to chunks placed in the middle of long contexts. If the expected chunk is at position 7 of 10, try reordering it to position 1 or 10.
3. **Inspect the prompt template instructions.** Read the system prompt and user prompt template carefully. Common bugs: instructions that tell the model to "use your own knowledge if the context is insufficient" (encourages hallucination), instructions that ask the model to "summarize" instead of "answer using only the provided context."

**Exit criteria:**
- Chunk in prompt, in a strong position, prompt instructions sound → advance to Layer 5.
- Chunk missing from final prompt → STOP. There's a bug between retrieval and prompt assembly. Find it.
- Chunk present but buried → STOP. Reorder; verify the fix.
- Prompt instructions are wrong → STOP. Fix the template.

## Layer 5 — Generation: the LLM had it and still got it wrong

The question: with everything below working, why did the LLM still produce a bad answer?

**Diagnostic actions:**

1. **Re-prompt with explicit grounding.** Ask the model to *quote* the chunk it used. If it can't quote anything, it ignored the context. If it quotes the wrong chunk, the prompt isn't directing attention well.
2. **Run the groundedness heuristic.** Use `rag-eval-harness/scripts/groundedness_heuristic.py` on the bad answer — does it extract entities/numbers not present in the retrieved chunks? Hallucinations confirmed.
3. **Test model size.** Run the same prompt against a smaller and a larger model. If smaller does worse and larger does the same as the current one, the model is at its ceiling on this task. If larger fixes it, you have a model-choice decision to make.

**Exit criteria:**
- Re-prompting with explicit grounding fixes it → STOP. The prompt template needs the grounding instruction baked in.
- Larger model fixes it → STOP. Cost vs quality decision; out of scope for this skill.
- Nothing fixes it → STOP. The task may not be solvable with current RAG architecture. Consider whether you need a different retrieval approach (e.g., a graph-style structured lookup) — `/rag-ladder-advisor` Step 4.

## Step 3: Fix recommendation

After stopping at a layer, deliver:

1. **The layer** — name it explicitly (e.g., "Layer 2 — Retrieval").
2. **The specific failure** — the evidence you found (e.g., "similarity between query embedding and expected chunk embedding is 0.18, far below the ~0.5 threshold").
3. **The smallest fix that would address it** — not the most thorough fix, the smallest one that would resolve this case. Big fixes wait until you've seen the pattern across multiple cases.
4. **The sibling skill to invoke next** if the fix is architectural:
   - Layer 1 (chunking) → `/rag-chunker`
   - Layer 2 or 3 (retrieval / ranking → architectural) → `/rag-ladder-advisor`
   - Any layer, no golden set exists → `/rag-eval-harness init`
   - Re-confirming after a fix → re-run `/rag-eval-harness` baseline.

## What this skill does NOT do

- Never auto-applies fixes — only recommends them.
- Never skips a layer to chase a hypothesis at a higher layer.
- Never blames the LLM (Layer 5) until layers 1–4 have all cleared.
- Never picks the user's stack — vector DBs (Pinecone, Weaviate, MongoDB Atlas, pgvector), embedding models, frameworks — names examples only.
