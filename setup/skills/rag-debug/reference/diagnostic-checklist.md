# RAG Debug — Diagnostic Checklist

Flat copy-pasteable version of the 5-layer protocol. Bash and Python one-liners are illustrative — adapt them to the user's vector DB, embedding model, and orchestration framework.

---

## Layer 1 — Ingestion

**Question:** Is the expected chunk in the corpus at all?

```bash
# Find the raw source — does the keyword appear in any source file?
grep -rni "EXPECTED_KEYWORD" path/to/raw_corpus/

# Find the chunked output — does the keyword survive chunking?
grep -ni "EXPECTED_KEYWORD" path/to/chunks.jsonl

# Count chunks per source — too few = chunking dropped or compressed content
jq -r '.source_id' path/to/chunks.jsonl | sort | uniq -c | sort -n
```

- [ ] Keyword found in raw source
- [ ] Keyword found in chunked corpus
- [ ] Chunk count per source is non-zero and reasonable
- [ ] If any unchecked → STOP. Bug is ingestion or chunking. Route to `/rag-chunker`.

---

## Layer 2 — Retrieval

**Question:** Can the system retrieve this specific chunk for a related query?

```python
# Pseudocode — adapt to your vector DB client.
# 1. Fetch the expected chunk by ID and confirm it's present.
chunk = vectordb.get_by_id("EXPECTED_CHUNK_ID")
print(chunk.text[:200], chunk.metadata, chunk.embedding[:5])

# 2. Embed the query and the chunk text with the SAME model used at index time.
q_emb = embed_model.embed("EXPECTED_QUERY")
c_emb = embed_model.embed(chunk.text)
similarity = cosine(q_emb, c_emb)
print("query-chunk cosine:", similarity)  # expect >= ~0.5 on a reasonable model

# 3. Confirm the embedding model is the same at query time as at index time.
print("index embed model:", index_metadata.embed_model)
print("query embed model:", current_embed_model)
```

- [ ] Chunk fetchable by ID
- [ ] Query–chunk cosine similarity is ≥ ~0.3 (above purely random)
- [ ] Index and query use the same embedding model
- [ ] If any unchecked → STOP. Either re-index, fix the model mismatch, or consider `/rag-ladder-advisor` for hybrid retrieval (BM25 + RRF).

---

## Layer 3 — Ranking

**Question:** Does the chunk appear within the top-k?

```python
# Run the same query with a much larger k.
results = vectordb.search(query="EXPECTED_QUERY", k=100)
for rank, r in enumerate(results, start=1):
    if r.id == "EXPECTED_CHUNK_ID":
        print(f"expected chunk is at rank {rank}")
        break

# Inspect the chunks ranked above the expected one.
for rank, r in enumerate(results[:20], start=1):
    print(rank, r.id, r.text[:100])
```

- [ ] Expected chunk appears in top-k (current production k)
- [ ] If not in current k but appears at higher k → ranking problem, not retrieval
- [ ] Distractors above it are inspected; their pattern is understood
- [ ] If unchecked → STOP. Either increase k, add metadata filtering, move to hybrid. Route to `/rag-ladder-advisor`.

---

## Layer 4 — Prompt / context-position

**Question:** Did the chunk reach the LLM, and in a usable position?

```python
# Capture the final prompt as actually sent to the LLM, after all template substitution.
final_prompt = build_prompt(query="...", retrieved_chunks=results)
print("=" * 60)
print(final_prompt)
print("=" * 60)
print("Expected chunk text present in prompt:",
      "EXPECTED_CHUNK_TEXT_FRAGMENT" in final_prompt)
print("Expected chunk position (1-indexed):",
      [i for i, c in enumerate(results, 1) if c.id == "EXPECTED_CHUNK_ID"])
```

- [ ] Expected chunk text is literally present in the final prompt
- [ ] Expected chunk is at position 1 or position k (avoid the middle)
- [ ] Prompt template instructions are sound:
  - [ ] No "use your own knowledge if context is insufficient" (encourages hallucination)
  - [ ] Explicit "answer using only the provided context"
  - [ ] Asks for citations / chunk IDs in the answer
- [ ] If any unchecked → STOP. Fix the template or prompt assembly.

---

## Layer 5 — Generation

**Question:** With everything below working, why did the LLM still get it wrong?

```python
# Force the LLM to cite which chunk it used.
strict_prompt = (
    "Using ONLY the following context, answer the question. "
    "Quote the exact text from the context that supports each claim, "
    "and cite the chunk ID. If the context does not contain the answer, say 'I do not have enough information.'\n\n"
    + final_prompt
)
print(llm.complete(strict_prompt))

# Run the groundedness heuristic.
# Uses /Users/.../rag-eval-harness/scripts/groundedness_heuristic.py — flags ungrounded entities/numbers.
# python3 path/to/groundedness_heuristic.py --answers answers.json
```

- [ ] Strict citation prompt is tried
- [ ] Groundedness heuristic is run; ungrounded residue inspected
- [ ] Same prompt tried against a smaller and a larger model — behavior compared
- [ ] If unchecked → STOP. Tune the prompt template, change the model, or escalate to architectural — `/rag-ladder-advisor`.

---

## Stopping rules (recap)

- Stop at the **first** layer where evidence is bad.
- Recommend the **smallest** fix that resolves the case.
- Route to the appropriate sibling skill (`/rag-chunker`, `/rag-ladder-advisor`, `/rag-eval-harness`).
- Do not blame the LLM (Layer 5) until Layers 1–4 are clean.
