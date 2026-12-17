---
name: rag-chunker
description: >
  Recommend and scaffold a chunking strategy for a RAG corpus. Inspects a sample of documents,
  classifies their structure (markdown, code, prose, mixed), recommends a strategy
  (fixed-size, sentence-aware, structure-aware, semantic), gives a chunk-size range with
  rationale, and provides a runnable Python scaffold. Use `/rag-chunker <path-to-corpus>`
  to analyze a corpus, or `/rag-chunker` to interview the user.
args:
  - name: corpus_path
    type: string
    description: Optional path to the corpus directory or a representative file.
allowed-tools: Read Grep Glob Bash
metadata:
  tags: rag, chunking, ingestion, retrieval
---

# RAG Chunker Invoked

## Step 1: Locate and sample the corpus

If `{{corpus_path}}` was provided:

```bash
# Inventory the corpus.
find "{{corpus_path}}" -type f \( -name "*.md" -o -name "*.txt" -o -name "*.py" -o -name "*.js" -o -name "*.ts" -o -name "*.html" -o -name "*.pdf" -o -name "*.json" \) | head -50
```

Pick a **stratified sample**: one small file, one medium file, one large file. Read enough of each to classify. Do not read every file.

If no path was provided, ask:

1. Where does the corpus live? (Path or description.)
2. What's the document type? (Markdown docs, source code, articles, support tickets, mixed.)
3. Roughly how many documents and how long is a typical one?

## Step 2: Classify document structure

For each sampled file, classify into one of these categories. Use grep/regex heuristics — show your reasoning and a confidence level.

| Category | Signals |
|---|---|
| **Markdown / structured** | Has `#`/`##`/`###` headers, lists (`- `, `* `, `1. `), code fences (``` ``` ```), tables. |
| **Code** | File extension is `.py`/`.js`/`.ts`/`.go`/etc.; presence of `def`, `function`, `class`, `import` patterns. |
| **Long prose** | Mostly text, few structural markers; long paragraphs separated by blank lines. |
| **Short snippets** | Many small documents (tweets, log lines, comments, FAQ entries) — typically < 200 tokens each. |
| **Mixed** | The corpus contains multiple of the above. Common in product docs (markdown + embedded code). |

Report your classification and confidence (high / medium / low). If confidence is low, sample more files before recommending.

## Step 3: Recommend a strategy

Map structure → strategy using the table below. Detailed rationale lives in [reference/strategies.md](./reference/strategies.md).

| Document type | Recommended strategy | Why |
|---|---|---|
| Long prose, few markers | **Fixed-size with overlap** | Simple, robust, no structure to exploit. Overlap covers cross-chunk references. |
| Markdown / structured docs | **Markdown structure-aware** | Headers are semantic boundaries; preserve them. Fall back to fixed within over-long sections. |
| Code | **AST / structure-aware** | Function and class boundaries are the right unit. Per-line chunking destroys semantics. |
| Legal / medical / academic | **Sentence-aware** | Sentence boundaries matter; cross-sentence splits break coherence. |
| Short snippets | **No chunking — one chunk per document** | Already at the right granularity. |
| Mixed corpus | **Per-type pipelines with a router** | Classify each document at ingest time; apply the matching strategy. |
| High-stakes retrieval where semantic boundaries matter | **Semantic chunking** | Use sparingly — expensive (requires an embedding pass). Justify with evals. |

State the recommendation with one sentence of rationale tied to the structure you classified.

## Step 4: Recommend chunk size

Load [reference/chunk-size-guide.md](./reference/chunk-size-guide.md) for the corpus-type × chunk-size table.

**General rules:**

- One chunk should hold **one useful idea**. Bigger isn't better.
- **Overlap ≈ 10% of chunk size** for fixed-size chunkers, to cover cross-chunk references. Skip overlap entirely for structure-aware chunkers — the structure boundaries already align.
- **Smaller chunks → higher precision, lower recall.** (Each chunk is more specific but you need more of them to cover an answer.)
- **Larger chunks → lower precision, higher recall.** (Each chunk has more context but more noise.)
- Default starting points (in tokens):
  - Long prose: 500 tokens with 50-token overlap.
  - Markdown sections: structure-aware; cap at 800 tokens with fall-back fixed-size split.
  - Code: one function / one class, capped at ~800 tokens.
  - Sentence-aware: pack sentences to ~400-token chunks, no overlap.

State the recommended size with rationale. Tell the user this is a starting point to **validate against the golden set**, not a final answer.

## Step 5: Provide the scaffold

Point the user at the matching template:

- Fixed-size → [templates/fixed_chunker.py](./templates/fixed_chunker.py)
- Sentence-aware → [templates/sentence_chunker.py](./templates/sentence_chunker.py)
- Markdown structure → [templates/markdown_structure_chunker.py](./templates/markdown_structure_chunker.py)
- Semantic (expensive — use sparingly) → [templates/semantic_chunker.py](./templates/semantic_chunker.py)

Each template is stdlib-only with optional graceful imports (`tiktoken`, `nltk`). Each accepts a file path or stdin and emits JSON Lines, one chunk per line.

## Step 6: Validate against a golden set

**Chunking changes invalidate baselines.** Any change here means re-running `/rag-eval-harness` to re-baseline:

1. Implement the new chunker.
2. Re-ingest the corpus.
3. Re-run all four heuristic metrics (precision@k, recall@k, groundedness, latency).
4. Compare to the previous baseline. If precision@k drops, the chunks may be too large; if recall@k drops, they may be too small.
5. Commit the new baseline.

Tell the user this loop explicitly. Without it, chunking changes are guesses.

## What this skill does NOT do

- Never auto-rewrites the user's ingestion code — only recommends and scaffolds.
- Never picks the embedding model (out of scope; that lives in retrieval, not chunking).
- Never defaults to semantic chunking. It is expensive and only justified by a documented retrieval failure that structure-aware/fixed-size approaches cannot fix.
- Never picks tokenizers — the templates accept either character-based or optional `tiktoken`-based counting.

## Cross-skill referrals

- After re-chunking → invoke `/rag-eval-harness` to re-baseline. Critical.
- If `/rag-debug` Layer 1 (ingestion / chunking) was the diagnosis → you came from there; the answer is here.
- If chunking is already correct but retrieval still fails → invoke `/rag-ladder-advisor` to consider an architectural climb.
