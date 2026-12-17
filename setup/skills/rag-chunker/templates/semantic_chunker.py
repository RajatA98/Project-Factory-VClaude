#!/usr/bin/env python3
"""
semantic_chunker.py — split a document at semantic topic shifts.

This chunker is EXPENSIVE — it requires an embedding pass during chunking. Use only when
simpler strategies (fixed-size, sentence-aware, structure-aware) have demonstrably failed
on this corpus.

The embedding function is parameterized — you supply it via the --embed-fn argument as a
"module:function" reference. The module must be importable and the function must accept a
list[str] and return a list[list[float]].

Algorithm:
  1. Sentence-split the document.
  2. Embed each sentence.
  3. Compute cosine similarity between adjacent sentence embeddings.
  4. Place a chunk boundary where the similarity drops more than `--threshold-std` standard
     deviations below the mean.
  5. Pack sentences within each boundary into chunks, capped at `--max` tokens.

Stdlib-only EXCEPT for the user's supplied embedding function.

Usage:
  python3 semantic_chunker.py --input doc.txt --embed-fn my_embeds:embed --max 800

Output: JSON Lines.
"""

from __future__ import annotations

import argparse
import importlib
import json
import math
import re
import sys
from pathlib import Path


def regex_sentence_split(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"'(])", text.strip()) if s]


def cosine(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def approx_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def load_embed_fn(spec: str):
    """Spec is 'module:function'. Returns the function."""
    if ":" not in spec:
        raise ValueError("--embed-fn must be of form 'module:function'.")
    mod_name, fn_name = spec.split(":", 1)
    mod = importlib.import_module(mod_name)
    return getattr(mod, fn_name)


def find_boundaries(sims: list[float], threshold_std: float) -> list[int]:
    """Indices (0-based, into sentence list) where a boundary should be placed *before*."""
    if not sims:
        return []
    mean = sum(sims) / len(sims)
    var = sum((s - mean) ** 2 for s in sims) / len(sims)
    std = math.sqrt(var) if var > 0 else 0.0
    threshold = mean - threshold_std * std
    boundaries = [i + 1 for i, s in enumerate(sims) if s < threshold]
    return boundaries


def chunk(text: str, embed_fn, max_tokens: int, threshold_std: float) -> list[dict]:
    sentences = regex_sentence_split(text)
    if len(sentences) <= 1:
        return [{"chunk_id": 0, "text": text}]
    embeddings = embed_fn(sentences)
    sims = [cosine(embeddings[i], embeddings[i + 1]) for i in range(len(embeddings) - 1)]
    boundaries = set(find_boundaries(sims, threshold_std))

    chunks: list[dict] = []
    buf: list[str] = []
    buf_tokens = 0
    chunk_id = 0
    for i, s in enumerate(sentences):
        s_tokens = approx_tokens(s)
        force_boundary = i in boundaries
        if buf and (force_boundary or buf_tokens + s_tokens > max_tokens):
            chunks.append({"chunk_id": chunk_id, "text": " ".join(buf)})
            chunk_id += 1
            buf = []
            buf_tokens = 0
        buf.append(s)
        buf_tokens += s_tokens
    if buf:
        chunks.append({"chunk_id": chunk_id, "text": " ".join(buf)})
    return chunks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--embed-fn", required=True, help='Embedding function reference: "module:function".')
    parser.add_argument("--max", type=int, default=800)
    parser.add_argument("--threshold-std", type=float, default=1.0,
                        help="Boundary at similarity drop > this many stdevs below mean.")
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8")
    embed_fn = load_embed_fn(args.embed_fn)
    for c in chunk(text, embed_fn, args.max, args.threshold_std):
        c["source"] = args.input
        print(json.dumps(c, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
