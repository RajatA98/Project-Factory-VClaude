#!/usr/bin/env python3
"""
markdown_structure_chunker.py — split a Markdown document on heading boundaries.

Each chunk corresponds to one heading section; the heading text is preserved as metadata.
If a section exceeds --max tokens, falls back to fixed-size splitting within that section.

Stdlib-only.

Usage:
  python3 markdown_structure_chunker.py --input path/to/doc.md --max 800 --fallback-size 500 --fallback-overlap 50

Output: JSON Lines on stdout, one chunk per line:
  {"chunk_id": 0, "source": "...", "headings": ["# H1", "## H2"], "text": "..."}
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$", re.MULTILINE)


def approx_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def split_sections(text: str) -> list[dict]:
    """Return a list of sections with their heading stack and body text."""
    sections: list[dict] = []
    heading_stack: list[tuple[int, str]] = []  # (level, text)
    cursor = 0
    # Find all heading positions.
    positions = [(m.start(), m.end(), len(m.group(1)), m.group(2)) for m in HEADING_RE.finditer(text)]
    positions.append((len(text), len(text), 0, ""))  # sentinel
    last_end = 0
    last_headings: list[str] = []
    for start, end, level, heading_text in positions:
        body = text[last_end:start].strip()
        if body or last_headings:
            sections.append({"headings": list(last_headings), "text": body})
        if level == 0:
            break
        # Update heading stack
        while heading_stack and heading_stack[-1][0] >= level:
            heading_stack.pop()
        heading_stack.append((level, heading_text))
        last_headings = [f"{'#' * lv} {h}" for lv, h in heading_stack]
        last_end = end
    return sections


def fixed_split(text: str, size: int, overlap: int) -> list[str]:
    if not text:
        return []
    step = size - overlap
    out: list[str] = []
    chars_per_chunk = size * 4
    chars_per_step = step * 4
    i = 0
    while i < len(text):
        out.append(text[i : i + chars_per_chunk])
        if i + chars_per_chunk >= len(text):
            break
        i += chars_per_step
    return out


def chunk(text: str, max_tokens: int, fallback_size: int, fallback_overlap: int) -> list[dict]:
    sections = split_sections(text)
    chunks: list[dict] = []
    chunk_id = 0
    for section in sections:
        body = section["text"]
        if not body:
            continue
        if approx_tokens(body) <= max_tokens:
            chunks.append({
                "chunk_id": chunk_id,
                "headings": section["headings"],
                "text": body,
            })
            chunk_id += 1
        else:
            for piece in fixed_split(body, fallback_size, fallback_overlap):
                chunks.append({
                    "chunk_id": chunk_id,
                    "headings": section["headings"],
                    "text": piece,
                })
                chunk_id += 1
    return chunks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--max", type=int, default=800)
    parser.add_argument("--fallback-size", type=int, default=500)
    parser.add_argument("--fallback-overlap", type=int, default=50)
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8")
    for c in chunk(text, args.max, args.fallback_size, args.fallback_overlap):
        c["source"] = args.input
        print(json.dumps(c, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
