#!/usr/bin/env python3
"""
fixed_chunker.py — sliding-window chunker by token count, with overlap.

Stdlib-only by default. If `tiktoken` is installed, uses real token counting; otherwise
falls back to a character-based approximation (4 chars ≈ 1 token).

Usage:
  python3 fixed_chunker.py --input path/to/file.txt --size 500 --overlap 50

Output: JSON Lines on stdout, one chunk per line:
  {"chunk_id": 0, "source": "...", "start": 0, "end": 500, "text": "..."}
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import tiktoken  # type: ignore

    _ENCODER = tiktoken.get_encoding("cl100k_base")

    def tokenize(text: str) -> list[int]:
        return _ENCODER.encode(text)

    def detokenize(tokens: list[int]) -> str:
        return _ENCODER.decode(tokens)

    TOKEN_MODE = "tiktoken"
except ImportError:
    # Fallback: char-based approximation. 1 "token" = 4 characters.
    def tokenize(text: str) -> list[int]:  # type: ignore[no-redef]
        return list(text)  # we use chars as pseudo-tokens

    def detokenize(tokens: list[int]) -> str:  # type: ignore[no-redef]
        return "".join(tokens)  # type: ignore[arg-type]

    TOKEN_MODE = "char-approx"


def chunk(text: str, size: int, overlap: int) -> list[dict]:
    if overlap >= size:
        raise ValueError(f"overlap ({overlap}) must be smaller than size ({size}).")
    tokens = tokenize(text)
    step = size - overlap
    chunks: list[dict] = []
    i = 0
    chunk_id = 0
    while i < len(tokens):
        window = tokens[i : i + size]
        chunks.append({
            "chunk_id": chunk_id,
            "start": i,
            "end": i + len(window),
            "text": detokenize(window),
        })
        chunk_id += 1
        if i + size >= len(tokens):
            break
        i += step
    return chunks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Path to a text file.")
    parser.add_argument("--size", type=int, default=500, help="Chunk size (default 500).")
    parser.add_argument("--overlap", type=int, default=50, help="Overlap (default 50).")
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8")
    print(f"# token_mode: {TOKEN_MODE}", file=sys.stderr)
    for c in chunk(text, args.size, args.overlap):
        c["source"] = args.input
        print(json.dumps(c, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
