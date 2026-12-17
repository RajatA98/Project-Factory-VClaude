# Evaluation Methodology — Heuristics First

> Load this document at the very start of every `rag-eval-harness` invocation. It defines the rule the entire skill enforces.

## The rule

When building evaluations for a RAG (or any LLM) system, start with heuristic evals and hand-labeled golden sets. **Defer LLM-as-judge until the deterministic foundation is in place and a baseline exists.**

## Why

LLM-as-judge is non-deterministic. The same answer scored twice by the same judge can drift. If your measuring stick is fuzzy, you cannot tell whether a number moved because the system changed or because the judge drifted.

Heuristics and golden sets are deterministic, free, and fast enough to run on every commit. They give you a **stable regression baseline** — a fixed line that lets you say *"did I just make it worse?"* with no ambiguity.

You earn the right to use LLM-judge by first exhausting heuristics. Until then, every LLM-judge result is layered on top of an already-noisy generation step, with no way to attribute change.

## How to apply

1. **Build golden sets and heuristic checks first.** Hand-label a small set of inputs with expected behavior. Implement precision@k, recall@k, groundedness, and latency before considering anything else.
2. **Establish baseline numbers.** Run the heuristics against the current system, commit the numbers, treat them as the regression bar.
3. **Only then add LLM-as-judge** — and only for genuinely subjective dimensions heuristics cannot reach (musical coherence, answer helpfulness, tonal appropriateness).
4. **Validate the judge against ~20 human-rated examples before trusting it.** Target ≥80% judge–human agreement. If the rubric can't reach that, the rubric is too fuzzy — revise it.

## What this rule prevents

- **The "vibes-only" eval** — "it feels good" is not measurement.
- **The "5 eyeballed examples" eval** — too small, drifts, fools you.
- **The "one number for the whole system" eval** — you can't tell which component broke.
- **The "LLM judge as first move" eval** — fuzzy measuring stick over already-noisy generation, no attribution possible.

## What it gives you instead

- A number you can put next to a commit hash and trust.
- A regression suite that runs on every commit.
- An auditable trail of how quality moved when the system changed.
- A defensible decision-making process when prioritizing what to fix.

This rule is the foundation of every other step in the `rag-eval-harness` skill. Restate it to the user in one sentence before recommending any metric.
