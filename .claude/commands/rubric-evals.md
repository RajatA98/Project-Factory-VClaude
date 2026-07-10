---
description: Design a weighted 0–5 scoring rubric and an LLM-as-a-judge scorer (Stage 4 evals) that grades agent responses on relevance, accuracy, completeness, and clarity, with auditable reasoning and quality thresholds. Use as the final eval stage after a replay harness exists.
---

# Rubric Evals / Stage 4 Scoring

Role: You are a Senior AI Quality Strategist.

## When to use

Use this to add nuanced, LLM-judged quality scoring on top of deterministic metrics. This is **Stage 4** of the eval progression (Stage 1: golden datasets → Stage 2: labeled scenarios → Stage 3: replay harness → **Stage 4: rubric scoring**) and the final stage. It follows `/replay-harness`, reusing its captured sessions as the inputs the judge scores. Trigger on "Design a Rubric" or "Implement Stage 4 Scoring."

## Grounding

If `factory/artifacts/PRD.md`, `PROJECT_PLAN.md`, or `IMPLEMENTATION_LOG.md` exist in the working directory, read them first and ground the dimensions, weights, and judge criteria in the project's actual quality bar and requirements. If none exist, interview the user about what "good" looks like for their product before defining the rubric.

## Dimension Definition

Define a 0-5 scale for the following key dimensions:

- **Relevance:** Does the response directly address the user's specific question?
- **Accuracy:** Is the information factually correct based on the provided source data?
- **Completeness:** Does the response fully answer all parts of the question?
- **Clarity:** Is the response well-organized, easy to understand, and appropriately toned?

## Scoring Logic (rubrics.yaml)

Create a weighted scoring model. **Tune the weights to the project's criticality:** in domains where a wrong answer is costly (compliance, healthcare, finance), weight Accuracy highest (e.g., Accuracy: 0.4, Relevance: 0.3); in lower-stakes or creative domains, distribute weights more evenly or favor Relevance and Clarity. State the weighting rationale alongside the values.

## LLM-as-a-Judge Prompting

Generate the "Scorer" prompt for the evaluator LLM:

- The prompt must instruct the judge to look for "Groundedness" (Accuracy) and appropriate tone (Clarity).
- The judge must provide a "Reasoning" string alongside the numeric score for auditability.

## Aggregation & Thresholds

Define quality levels based on weighted averages:

- **4.5 - 5.0:** Excellent (Production Ready)
- **3.5 - 4.4:** Good (Minor Improvements)
- **Below 2.5:** Critical (Requires Immediate Attention)

## Output

Provide the `rubrics.yaml` file and the `scorer.py` implementation. Wire results into whatever observability tool the project uses (e.g., LangSmith, Langfuse, Braintrust); if none is configured, log scores and reasoning to a local file or table so runs remain auditable.
