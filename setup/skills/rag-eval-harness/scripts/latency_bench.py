#!/usr/bin/env python3
"""
latency_bench.py — measure p50/p95/p99 latency across a golden-set of queries.

Two modes:
  1. --measurements: supply latencies already collected, as JSON of {"id", "latencies": [ms,...]}.
  2. --command: supply a shell command template (using {query}); the script runs it N times per
     query and times each invocation.

Stdlib-only.
"""

from __future__ import annotations

import argparse
import json
import shlex
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


def load_json(path: str | None) -> Any:
    if not path:
        return None
    return json.loads(Path(path).read_text())


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    k = (len(s) - 1) * p
    f = int(k)
    c = min(f + 1, len(s) - 1)
    if f == c:
        return s[f]
    return s[f] + (s[c] - s[f]) * (k - f)


def time_command(cmd_template: str, query: str) -> float:
    cmd = cmd_template.format(query=shlex.quote(query))
    start = time.perf_counter()
    subprocess.run(cmd, shell=True, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return (time.perf_counter() - start) * 1000.0  # ms


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--golden", help="Golden set JSON (used in --command mode).")
    parser.add_argument(
        "--measurements",
        help='Pre-collected latencies. JSON list of {"id", "latencies": [ms, ...]}.',
    )
    parser.add_argument(
        "--command",
        help='Shell command template; {query} is substituted with each golden query (quoted).',
    )
    parser.add_argument("--n", type=int, default=5, help="Repetitions per query in --command mode.")
    args = parser.parse_args()

    if not args.measurements and not args.command:
        parser.error("Provide either --measurements or --command.")

    samples: list[float] = []

    if args.measurements:
        data = load_json(args.measurements) or []
        for row in data:
            samples.extend(float(x) for x in row.get("latencies", []))
    else:
        golden = load_json(args.golden) or []
        if not golden:
            parser.error("--command requires --golden.")
        for row in golden:
            query = row.get("query", "")
            for _ in range(args.n):
                samples.append(time_command(args.command, query))

    if not samples:
        print(json.dumps({"metric": "latency", "error": "no samples collected"}, indent=2))
        return 1

    out = {
        "metric": "latency",
        "unit": "ms",
        "n_samples": len(samples),
        "p50": percentile(samples, 0.50),
        "p95": percentile(samples, 0.95),
        "p99": percentile(samples, 0.99),
        "mean": statistics.fmean(samples),
        "max": max(samples),
        "min": min(samples),
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
