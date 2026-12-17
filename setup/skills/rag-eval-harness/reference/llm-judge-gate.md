# LLM-Judge Gate — Runbook

This document is the full procedure for `/rag-eval-harness judge`. It exists to make adopting LLM-as-judge **deliberate, gated, and validated** — not a casual default.

## The four gate conditions

Before adding any LLM-judge to the eval suite, ALL four conditions must be met. The skill prints them and verifies each one explicitly. If any fails, the skill stops and routes the user back to building heuristics.

### Condition 1 — Coverage

All four deterministic metrics are implemented and running in CI:
- precision@k
- recall@k
- groundedness (heuristic)
- latency

If any of these is missing, the user has not yet earned the right to add LLM-judge. Building heuristics is cheaper, faster, and more durable than the judge they're tempted to reach for.

### Condition 2 — Dimension named

The user must name the specific subjective dimension that heuristics genuinely cannot reach.

**Acceptable dimensions:**
- "Musical coherence" — does the generated Suno prompt produce internally-consistent music?
- "Answer helpfulness" — is the answer actually useful, given that all the facts are present?
- "Tonal appropriateness" — does the tone match the brand voice?
- "Argument quality" — is the reasoning sound, not just factually correct?

**Unacceptable dimensions:**
- "General quality" — too vague to score reliably.
- "Goodness" — meaningless.
- "Whether it's right" — heuristics cover this; you're being lazy.
- Anything you can rephrase as "would the heuristic groundedness check answer this?"

### Condition 3 — Explicit acknowledgement

The user must say, in approximately this form:

> *"I confirm heuristics are exhausted and a judge is needed for [dimension]."*

The phrasing matters. It forces the user to own the decision. Without this exact-shape acknowledgement, the skill stops.

### Condition 4 — Validation plan

The user must agree to:

1. Score ~20 examples by hand for the named dimension.
2. Run the LLM-judge against the same 20 examples.
3. Compute judge-vs-human agreement (% of examples where the judge picked the human's score, or within one level on a multi-level rubric).
4. Require ≥80% agreement before the judge is trusted in CI.

If agreement is below 80%, the rubric is too fuzzy — iterate the rubric until it lands.

## Rubric design (after gate passes)

A good rubric has:

- **Exactly one dimension** — never bundle "is it good" into one judge call. Score one thing at a time.
- **3–5 levels** — fewer than 3 is binary and brittle; more than 5 is harder for the judge to discriminate.
- **Concrete anchors at each level** — not "good" or "bad", but *examples* of what each level looks like.

Example for musical coherence (Crate):

| Level | Anchor |
|---|---|
| 1 | The prompt mixes incompatible genres (e.g., "death metal lullaby"). No coherent musical direction. |
| 2 | The prompt names a genre but the supporting details contradict it (e.g., "ambient ... 180 BPM dance beat"). |
| 3 | The prompt is internally consistent on genre and tempo, but lacks emotional or stylistic cohesion. |
| 4 | The prompt is consistent on genre, tempo, and mood, but doesn't tie the elements into a memorable artistic direction. |
| 5 | The prompt reads like a producer's reference brief — coherent across genre, tempo, mood, instrumentation, and artistic intent. |

## Self-agreement check

Run the judge twice on the same 20 examples. Self-agreement should be ≥85%. If it's below:

- The rubric is too fuzzy → revise.
- The model is too small for this rubric → upgrade temporarily, see if it improves.
- The dimension itself is fundamentally subjective and human raters wouldn't agree either → reconsider whether to score it at all.

## Model choice

- **First choice:** a fast small model (Claude Haiku, GPT-4o-mini). These are sufficient for rubric scoring once the rubric is good.
- **Avoid:** the largest model in the lineup. It doesn't reliably help on scoring, and it costs 10–20× more.
- **Use the big model for rubric design**, not rubric scoring. Have the big model help you write the rubric; have the small model apply it.

## CI placement

- Heuristic metrics: every commit. Cheap and fast.
- LLM-judge: PRs that touch retrieval or generation. Too slow and expensive for every commit.
- Validation set (20 human-rated examples): re-run agreement check whenever you change the rubric or the judge model.

## When to reconsider

If, after running the judge for several weeks, you notice it has stopped catching things heuristics also catch — fold it back into heuristics. If you notice it catches problems heuristics never see — promote those patterns into new heuristics where possible. LLM-judge should always be the smallest part of your eval suite; heuristics should always be the largest.
