# Chunk-Size Guide

Recommended starting sizes by corpus type. **Starting points, not final answers** — validate against the golden set and tune.

## The size–precision–recall tradeoff

| Chunk size | Precision | Recall | Best for |
|---|---|---|---|
| Small (~200 tokens) | **High** | Low | Pinpoint factual queries, FAQ |
| Medium (~500 tokens) | Medium | Medium | General-purpose RAG (default) |
| Large (~1000+ tokens) | Low | **High** | Long-form Q&A, synthesis tasks |

A smaller chunk is more specific — when you retrieve it, the relevant fragment is a high fraction of the chunk (high precision). But you need to retrieve more chunks to cover an answer, and any single retrieval might miss the right one (lower recall).

A larger chunk has more context — more likely to contain the answer somewhere (high recall). But more of the chunk is irrelevant, distracting the LLM (lower precision).

## Recommended starting sizes

| Corpus type | Chunker | Chunk size | Overlap | Rationale |
|---|---|---|---|---|
| **Long prose** (articles, books, essays) | fixed-size | 500 tokens | 50 tokens (10%) | Robust default; overlap covers cross-chunk references |
| **Markdown docs** | structure-aware | up to 800 tokens per section; fall back to 500/50 | 0 between sections | Sections are natural units; headers are free metadata |
| **Source code** | AST-aware | one function/class; cap 800 | 0 | Functions are the right semantic unit |
| **Legal text** | sentence-aware | 400 tokens (packed) | 0 | Each sentence may be load-bearing; never split |
| **Medical text** | sentence-aware | 400 tokens (packed) | 0 | Same reasoning as legal |
| **Academic papers** | structure-aware | 600 tokens per section; fall back to fixed | 0 | Sections (Abstract, Methods, Results) are units |
| **Support tickets / FAQ** | one chunk per item | N/A — entry IS the chunk | 0 | Already at the right granularity |
| **Mixed corpus** | per-type pipelines | per-type defaults above | per-type | Classify each doc at ingest time; route |

## Overlap rules

- **Use overlap (≈10% of chunk size) only with fixed-size chunkers.** It covers cross-chunk references that fixed-size splits create.
- **Skip overlap with structure-aware and sentence-aware chunkers.** Structure already aligns the boundaries; overlap is wasted storage.
- **Higher overlap (20–25%) for very long documents** where a single fact may span multiple paragraphs (e.g., long-form journalism, transcripts).

## Re-tuning loop

1. Start with the table defaults for your corpus type.
2. Run `/rag-eval-harness init` to establish a baseline at these sizes.
3. Halve the chunk size; re-baseline. Observe the precision/recall shift.
4. Double the original chunk size; re-baseline.
5. Pick the configuration that maximizes the metric you care about most.

If precision is low at every size, the problem is not chunk size — it's retrieval (run `/rag-debug` Layer 2/3) or chunking *strategy* (run `/rag-chunker` to reconsider strategy).
