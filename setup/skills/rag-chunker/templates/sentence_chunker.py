#!/usr/bin/env python3
"""
sentence_chunker.py — split on sentence boundaries; pack to a token budget.

Stdlib-only by default. If `nltk` is installed and its `punkt` data is available,
uses the higher-quality sentence splitter; otherwise falls back to a regex splitter.

Usage:
  python3 sentence_chunker.py --input path/to/file.txt --max 400

Output: JSON Lines on stdout.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Regex sentence splitter — handles common abbreviations to avoid over-splitting.
ABBREV = {"mr", "mrs", "ms", "dr", "prof", "jr", "sr", "st", "vs", "etc", "e.g", "i.e", "no", "fig"}


def regex_sentence_split(text: str) -> list[str]:
    candidates = re.split(r"(?<=[.!?])\s+(?=[A-Z\"'(])", text.strip())
    out: list[str] = []
    for c in candidates:
        if not c:
            continue
        if out and out[-1].rstrip(". ").split()[-1].lower() in ABBREV:
            out[-1] = out[-1] + " " + c
        else:
            out.append(c)
    return out


try:
    import nltk  # type: ignore

    try:
        nltk.data.find("tokenizers/punkt")
        SPLIT_MODE = "nltk"

        def sentence_split(text: str) -> list[str]:
            return nltk.sent_tokenize(text)
    except LookupError:
        SPLIT_MODE = "regex (nltk installed but punkt missing — run nltk.download('punkt'))"
        sentence_split = regex_sentence_split  # type: ignore[assignment]
except ImportError:
    SPLIT_MODE = "regex"
    sentence_split = regex_sentence_split


def approx_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def pack(sentences: list[str], max_tokens: int) -> list[dict]:
    chunks: list[dict] = []
    buf: list[str] = []
    buf_tokens = 0
    chunk_id = 0
    for s in sentences:
        s_tokens = approx_tokens(s)
        if buf and buf_tokens + s_tokens > max_tokens:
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
    parser.add_argument("--max", type=int, default=400, help="Max tokens per chunk.")
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8")
    print(f"# split_mode: {SPLIT_MODE}", file=sys.stderr)
    sentences = sentence_split(text)
    for c in pack(sentences, args.max):
        c["source"] = args.input
        print(json.dumps(c, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
