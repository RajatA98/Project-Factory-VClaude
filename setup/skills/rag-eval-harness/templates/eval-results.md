# RAG Eval Results

**Date:** _(YYYY-MM-DD)_
**System version / commit:** _(git SHA or version tag)_
**Golden-set version:** _(e.g., v1)_

## Summary

_One-paragraph summary of the run — what was tested, what changed since baseline, any flags._

## Baseline numbers

| Metric | k | Value | Notes |
|---|---|---|---|
| precision@k | 1 | _0.00_ | |
| precision@k | 3 | _0.00_ | |
| precision@k | 5 | _0.00_ | |
| precision@k | 10 | _0.00_ | |
| recall@k | 5 | _0.00_ | |
| recall@k | 10 | _0.00_ | |
| recall@k | 20 | _0.00_ | |
| groundedness (heuristic) | — | _0.00_ | Residue items flagged: _N_ |
| latency p50 | — | _0.000s_ | |
| latency p95 | — | _0.000s_ | |
| latency p99 | — | _0.000s_ | |

## Regression check (vs previous baseline)

| Metric | Previous | Current | Δ | Verdict |
|---|---|---|---|---|
| precision@5 | _0.00_ | _0.00_ | _+0.00_ | ✅ / ⚠️ / ❌ |
| recall@10 | _0.00_ | _0.00_ | _+0.00_ | ✅ / ⚠️ / ❌ |
| groundedness | _0.00_ | _0.00_ | _+0.00_ | ✅ / ⚠️ / ❌ |
| latency p95 | _0.000s_ | _0.000s_ | _+0.000s_ | ✅ / ⚠️ / ❌ |

## Failure cases

_List queries from the golden set where this run produced worse results than baseline. For each: query, what was expected, what was returned, hypothesized layer (use rag-debug to drill in)._

## Conclusions

_What changed since baseline. Whether to ship. Whether to call rag-debug on specific failures. Whether to consider an architectural climb (rag-ladder-advisor)._

## LLM-judge results (only if gate passed)

_Skip this section unless rag-eval-harness/reference/llm-judge-gate.md gate is fully cleared._

| Dimension | Mean score | Median | Judge–human agreement |
|---|---|---|---|
| _e.g., musical coherence_ | _0.0/5_ | _0.0/5_ | _0%_ |
