#!/usr/bin/env python3
"""
recall_at_k.py — compute recall@k for a RAG retrieval system against a golden set.

Inputs (JSON on stdin or via --golden / --results):
  golden: list of {"id": int|str, "query": str, "expected_doc_ids": [str, ...]}
  results: list of {"id": int|str, "retrieved_doc_ids": [str, ...]}

Output:
  recall@k for k in {5, 10, 20} averaged across queries, printed as JSON.

Stdlib-only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

DEFAULT_KS = (5, 10, 20)


def load_json(path: str | None, fallback_stdin_key: str | None = None) -> Any:
    if path:
        return json.loads(Path(path).read_text())
    raw = sys.stdin.read()
    blob = json.loads(raw) if raw.strip() else {}
    if fallback_stdin_key and fallback_stdin_key in blob:
        return blob[fallback_stdin_key]
    return blob


def recall_at_k(retrieved: list[str], expected: list[str], k: int) -> float:
    if not expected:
        return 0.0
    top_k = set(retrieved[:k])
    expected_set = set(expected)
    hits = len(top_k & expected_set)
    return hits / len(expected_set)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--golden", help="Path to golden-set JSON.")
    parser.add_argument("--results", help="Path to retrieval-results JSON.")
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
            per_k[k].append(recall_at_k(retrieved, expected, k))

    out = {
        "metric": "recall_at_k",
        "n_queries": len(golden),
        "n_missing_results": missing,
        "ks": {str(k): (sum(scores) / len(scores) if scores else 0.0) for k, scores in per_k.items()},
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
