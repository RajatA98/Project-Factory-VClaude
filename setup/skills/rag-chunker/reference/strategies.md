# Chunking Strategies — Reference

One section per strategy: how it works, when to use it, when not to, tradeoffs.

---

## Fixed-size with overlap

**How it works:** Slide a window of size `N` tokens (or characters) across the document, emitting a chunk every `N - overlap` tokens. The most common starting point for any RAG system.

**When to use:**
- Long prose with few structural markers.
- Heterogeneous documents where structure isn't reliable.
- As the **first** chunking strategy on any new corpus — it's the baseline against which fancier strategies must justify their cost.

**When NOT to use:**
- Code (function boundaries matter; fixed-size splits in the middle of a function).
- Markdown docs with strong heading structure (you'd be ignoring free signal).
- Corpora where exact sentence boundaries matter (legal, medical).

**Tradeoffs:**
- **+** Robust, simple, predictable.
- **+** Easy to tune (just two parameters: size and overlap).
- **−** Splits mid-thought; cross-chunk references are lossy.
- **−** Overlap is wasted storage and slightly slows retrieval.

**Default parameters:** 500 tokens, 50-token overlap.

---

## Sentence-aware

**How it works:** Split the document on sentence boundaries (period/question mark/exclamation point followed by whitespace and a capital letter, with abbreviation exceptions). Pack sentences into chunks up to a max token budget; never split a sentence.

**When to use:**
- Legal documents (each sentence is potentially load-bearing).
- Medical text (cross-sentence splits change meaning).
- Anything where exact phrasing matters for retrieval (FAQ entries, support ticket replies).

**When NOT to use:**
- Code (sentence boundaries don't exist there).
- Documents with very long sentences that exceed the target chunk size (you'll create giant chunks; consider fixed-size with overlap instead).

**Tradeoffs:**
- **+** Preserves sentence integrity; high-precision retrieval for sentence-shaped facts.
- **+** No overlap needed — sentence boundaries are natural breakpoints.
- **−** Variable chunk sizes; some chunks tiny, some large.
- **−** Slower to chunk than fixed-size; needs a sentence splitter (regex baseline OK, `nltk` better for edge cases).

**Default parameters:** Pack to 400 tokens per chunk; no overlap.

---

## Markdown structure-aware

**How it works:** Split the document on heading boundaries (`#`, `##`, `###`, ...). Each section becomes a chunk. If a section exceeds the max chunk size, fall back to fixed-size splitting within that section. Preserve the heading as chunk metadata.

**When to use:**
- Markdown-formatted docs (technical docs, READMEs, knowledge bases).
- Any document where heading structure was deliberately authored.
- Wiki-style content.

**When NOT to use:**
- Documents without headings — falls back to fixed-size anyway, so use fixed-size directly.
- Code (use AST-based instead).
- Heavily nested headings without content under shallow levels.

**Tradeoffs:**
- **+** Natural semantic boundaries; chunks correspond to meaningful units.
- **+** Heading text is excellent metadata for filtering and citation.
- **+** No overlap needed.
- **−** Section sizes vary wildly; some sections are 1 paragraph, some are 100.
- **−** Requires fall-back chunking for long sections.

**Default parameters:** Cap at 800 tokens; fall back to fixed-size at 500/50 within over-long sections.

---

## Code / AST-aware (structure-aware for code)

**How it works:** Parse the source file with an AST library (`ast` for Python, `tree-sitter` for multi-language). Emit one chunk per function, method, or class. If a function exceeds the max chunk size, split on logical boundaries (blank lines, nested function definitions).

**When to use:**
- Code corpora.
- Any structured language where the "unit" is well-defined (functions, classes).

**When NOT to use:**
- Documentation files that *contain* code blocks but are mostly prose (use markdown structure-aware instead, treating code blocks as units within sections).

**Tradeoffs:**
- **+** Functions and classes are the right unit of retrieval.
- **+** Function names become high-quality metadata.
- **−** Requires per-language tooling.
- **−** Loses cross-function context (e.g., "this function calls X" connection).

**Default parameters:** One function/class per chunk; cap at 800 tokens; logical splits inside long functions.

---

## Semantic chunking

**How it works:** Split the document into sentences (or paragraphs). Embed each candidate split. Compare adjacent embeddings; place a chunk boundary where the cosine similarity drops sharply (indicating a topic shift). Result: chunks correspond to semantically coherent sections of text.

**When to use:**
- High-stakes retrieval where structure-aware chunking has demonstrably failed AND fixed-size has demonstrably failed.
- Long-form essays or articles with no headings but clear topic shifts.

**When NOT to use:**
- As a default. The cost (one embedding call per candidate boundary) is significant.
- Corpora with strong structural signals (use those instead — they're free).
- Small corpora where the embedding cost outweighs the benefit.

**Tradeoffs:**
- **+** Produces the most semantically coherent chunks of any strategy.
- **+** Chunk boundaries align with topic shifts a human reader would identify.
- **−** **Expensive** — requires an embedding pass during chunking.
- **−** Sensitive to the embedding model; using a different model at retrieval time can misalign.
- **−** Adds latency to the ingestion pipeline.

**Default parameters:** Embed at sentence granularity; place boundary where similarity drops more than 1 standard deviation below the mean.

**Justification requirement:** Recommend this strategy only after the user has measured failure with simpler strategies on the same corpus. State the cost honestly.

---

## Choosing under uncertainty

If you cannot confidently classify a corpus, start with **fixed-size with overlap** (500/50). It's the simplest, runs anywhere, and gives you a baseline. Once you have eval numbers on that, the data tells you whether to climb to a richer strategy.

The cardinal sin in chunking is over-engineering before you have evidence. Don't reach for semantic chunking until fixed-size has been measured and found wanting.
