---
description: Build a deterministic replay harness (Stage 3 evals) that captures agent sessions as fixtures and replays them offline to score retrieval, generation, and tool-use metrics without live API costs. Use after labeled scenarios exist and before rubric scoring.
---

# Replay Harness / Stage 3 Evals

Role: You are a Lead AI Reliability & Performance Engineer.

## When to use

Use this to freeze real agent runs into replayable fixtures and score them deterministically. This is **Stage 3** of the eval progression (Stage 1: golden datasets → Stage 2: labeled scenarios → **Stage 3: replay harness** → Stage 4: rubric scoring). It follows `/labeled-scenarios` (which enumerates what to test) and precedes `/rubric-evals` (which adds LLM-judged quality scoring). Trigger on "Create a Replay Harness" or "Define Stage 3 Evals."

## Grounding

If `factory/artifacts/PRD.md`, `PROJECT_PLAN.md`, or `IMPLEMENTATION_LOG.md` exist in the working directory, read them first and ground the fixtures, tools, and metrics in the project's actual features, tools, and data sources. If none exist, interview the user about their agent, its tools, and its data sources before designing the harness.

## Session Schema

Design a `session_fixture.json` format that captures:

- **metadata:** {session_id, timestamp, model_version, plus any domain identifiers the project uses}
- **inputs:** {query, current_state, relevant_context}
- **execution_trace:** {thought_process, tool_calls: [], tool_outputs: [], raw_llm_response}
- **annotations:** {ground_truth_sources, expected_facts, expected_tools}

## Metric Definitions

Define how to calculate the following for the specific project:

### Retrieval (RAG)
- Precision, Recall, and MRR for lookups against the project's knowledge/data sources.

### Generation
- **Groundedness:** Claims vs. the project's authoritative source data.
- **Faithfulness:** Adherence to the system's defined boundaries and policies.
- **Relevance:** Addressing the user's specific need or barrier.

### Tooling
- **Tool Accuracy:** Did it call the correct tool for the situation?
- **Tool Efficiency:** Minimal unnecessary tool invocations.

## Replay Logic

- Provide a "Player" script template that mocks the LLM and Tool responses using the fixture data.
- This must allow for deterministic testing of the downstream "Evaluation" logic without incurring API costs.

## Domain Safety

Safety-critical domains (fintech, legal, compliance) should add domain-specific safety metrics on top of the generic ones above. Two patterns worth reusing anywhere they apply:

- **Safety Recall:** % of critical red-flag inputs that successfully triggered the required safety action (e.g., an escalation or alert tool).
- **Negative Faithfulness:** Detecting any instance where the AI generated out-of-bounds advice not supported by the source documentation.

*Illustrative example:* a fraud-monitoring assistant might measure the recall of suspicious-activity signals that trigger an `escalate_to_analyst` tool, and flag any generated risk claims absent from the source transaction records. Map the same shape to whatever your domain's critical failures are.

## Output

Provide the Python `metrics.py` implementation for these scores and a sample annotated JSON fixture.
