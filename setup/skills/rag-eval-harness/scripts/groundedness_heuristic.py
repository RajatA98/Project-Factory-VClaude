#!/usr/bin/env python3
"""
groundedness_heuristic.py — flag ungrounded claims in a generated answer using regex.

Extracts entities and numerals from the answer and checks each appears (case-insensitive
substring match) in the concatenated retrieved chunks. Items that don't appear are the
"ungrounded residue."

KNOWN BLIND SPOTS (document these in eval-results.md):
  - Paraphrased references ("the company" instead of "Acme Corp") are flagged as missing.
  - Lowercase entities (most product names, jargon) are not extracted at all.
  - Logical contradictions where every fact is present but the conclusion is wrong.
  - Subjective claims like "the most important factor."

This is intentionally a cheap, deterministic baseline — not a full hallucination detector.

Inputs (JSON on stdin or via --answers):
  answers: list of {"id": int|str, "answer": str, "retrieved_chunks": [str, ...]}

Output:
  groundedness score per query and aggregate, printed as JSON.

Stdlib-only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# Capitalized 1-4 word proper-noun-shaped phrases (e.g., "Acme Corp", "New York City").
PROPER_NOUN_RE = re.compile(r"\b(?:[A-Z][a-zA-Z0-9&.\-]+(?:\s+[A-Z][a-zA-Z0-9&.\-]+){0,3})\b")
# Bare numbers, percentages, money, years.
NUMBER_RE = re.compile(r"(?<![A-Za-z])(?:\$?\d{1,3}(?:,\d{3})+|\$?\d+(?:\.\d+)?%?)(?![A-Za-z])")
# ISO-ish dates and Month-Day-Year.
DATE_RE = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}|"
    r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4})\b"
)

# Common stopword-shaped capitalized tokens to ignore (sentence starters, etc.).
STOPWORDS = {
    "The", "This", "That", "These", "Those", "It", "Its", "An", "A", "And", "But", "Or",
    "If", "Then", "Otherwise", "So", "Because", "However", "Therefore", "Thus", "Also",
    "I", "You", "We", "They", "He", "She", "Yes", "No", "First", "Second", "Third",
    "Last", "Next", "Here", "There", "Note", "Important",
}


def load_json(path: str | None, fallback_stdin_key: str | None = None) -> Any:
    if path:
        return json.loads(Path(path).read_text())
    raw = sys.stdin.read()
    blob = json.loads(raw) if raw.strip() else {}
    if fallback_stdin_key and fallback_stdin_key in blob:
        return blob[fallback_stdin_key]
    return blob


def extract_claims(text: str) -> list[str]:
    """Pull proper nouns, numerals, and dates from text. Return deduplicated list."""
    raw: list[str] = []
    raw.extend(m.group(0) for m in PROPER_NOUN_RE.finditer(text))
    raw.extend(m.group(0) for m in NUMBER_RE.finditer(text))
    raw.extend(m.group(0) for m in DATE_RE.finditer(text))
    seen: set[str] = set()
    out: list[str] = []
    for item in raw:
        item = item.strip().strip(".,;:")
        if not item or item in STOPWORDS:
            continue
        key = item.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


def check_grounding(claims: list[str], chunks_text: str) -> tuple[list[str], list[str]]:
    """Return (grounded, ungrounded) lists. Substring check, case-insensitive."""
    haystack = chunks_text.lower()
    grounded: list[str] = []
    ungrounded: list[str] = []
    for claim in claims:
        if claim.lower() in haystack:
            grounded.append(claim)
        else:
            ungrounded.append(claim)
    return grounded, ungrounded


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answers", help="Path to answers JSON.")
    args = parser.parse_args()

    answers = load_json(args.answers, fallback_stdin_key="answers")

    per_query = []
    total_extracted = 0
    total_grounded = 0
    for row in answers:
        claims = extract_claims(row.get("answer", ""))
        chunks_text = "\n".join(row.get("retrieved_chunks", []))
        grounded, ungrounded = check_grounding(claims, chunks_text)
        score = (len(grounded) / len(claims)) if claims else 1.0
        per_query.append({
            "id": row["id"],
            "n_extracted": len(claims),
            "n_grounded": len(grounded),
            "n_ungrounded": len(ungrounded),
            "score": score,
            "ungrounded_residue": ungrounded,
        })
        total_extracted += len(claims)
        total_grounded += len(grounded)

    aggregate_score = (total_grounded / total_extracted) if total_extracted else 1.0
    out = {
        "metric": "groundedness_heuristic",
        "n_queries": len(answers),
        "aggregate_score": aggregate_score,
        "total_extracted": total_extracted,
        "total_grounded": total_grounded,
        "per_query": per_query,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
