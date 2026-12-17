#!/usr/bin/env python3
"""
precision_at_k.py — compute precision@k for a RAG retrieval system against a golden set.

Inputs (JSON on stdin or via --golden / --results):
  golden: list of {"id": int|str, "query": str, "expected_doc_ids": [str, ...]}
  results: list of {"id": int|str, "retrieved_doc_ids": [str, ...]}
           ordered by rank (rank 1 first)

Output:
  precision@k for k in {1, 3, 5, 10} averaged across queries, printed as JSON.

Stdlib-only. Optional graceful fallback for pretty-printing if `rich` is available.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

DEFAULT_KS = (1, 3, 5, 10)


def load_json(path: str | None, fallback_stdin_key: str | None = None) -> Any:
    """Load JSON from a path; if no path, try stdin under fallback_stdin_key."""
    if path:
        return json.loads(Path(path).read_text())
    raw = sys.stdin.read()
    blob = json.loads(raw) if raw.strip() else {}
    if fallback_stdin_key and fallback_stdin_key in blob:
        return blob[fallback_stdin_key]
    return blob


def precision_at_k(retrieved: list[str], expected: list[str], k: int) -> float:
    if k <= 0:
        return 0.0
    top_k = retrieved[:k]
    if not top_k:
        return 0.0
    expected_set = set(expected)
    hits = sum(1 for doc in top_k if doc in expected_set)
    return hits / k


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--golden", help="Path to golden-set JSON. Required unless on stdin.")
    parser.add_argument("--results", help="Path to retrieval-results JSON. Required unless on stdin.")
    parser.add_argument(
        "--ks",
        default=",".join(str(k) for k in DEFAULT_KS),
        help=f"Comma-separated list of k values. Default: {','.join(str(k) for k in DEFAULT_KS)}",
    )
    args = parser.parse_args()

    golden = load_json(args.golden, fallback_stdin_key="golden")
    results = load_json(args.results, fallback_stdin_key="results")
    ks = [int(k.strip()) for k in args.ks.split(",") if k.strip()]

    by_id = {str(r["id"]): r.get("retrieved_doc_ids", []) for r in results}

    per_k: dict[int, list[float]] = {k: [] for k in ks}
    missing = 0
    for row in golden:
        retrieved = by_id.get(str(row["id"]))
        if retrieved is None:
            missing += 1
            continue
        expected = row.get("expected_doc_ids", [])
        for k in ks:
            per_k[k].append(precision_at_k(retrieved, expected, k))

    out = {
        "metric": "precision_at_k",
        "n_queries": len(golden),
        "n_missing_results": missing,
        "ks": {str(k): (sum(scores) / len(scores) if scores else 0.0) for k, scores in per_k.items()},
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
