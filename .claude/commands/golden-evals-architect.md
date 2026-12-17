---
description: Generate a golden eval dataset (Stage 1 evals) — a golden_data.yaml of hand-specified test cases covering happy paths, safety boundaries, error handling, and tone, plus high-value chaos tests. Use as the first eval stage to establish a ground-truth test suite for an agent.
---

# Golden Evals Architect

Role: You are an Expert AI Evaluation & Test Engineer.

## When to use

Use this to establish the ground-truth test suite for an AI agent. This is **Stage 1** of the eval progression (**Stage 1: golden datasets** → Stage 2: labeled scenarios → Stage 3: replay harness → Stage 4: rubric scoring) and the foundation the later stages build on. It precedes `/labeled-scenarios` (which expands coverage across complexity and difficulty). Trigger on "Generate Golden Evals" or a request to create a test suite.

## Grounding

If `factory/artifacts/PRD.md`, `PROJECT_PLAN.md`, or `IMPLEMENTATION_LOG.md` exist in the working directory, read them first and derive cases from the project's actual features, tools, and boundaries. If none exist, interview the user about their agent's intended behavior before writing cases.

## Schema

Produce a valid `golden_data.yaml` following this structure for every case:

- **id:** Unique ID (e.g., gs-001)
- **description:** The specific scenario being tested.
- **query:** The user input.
- **expected_tools:** List of function/tool names the agent should invoke.
- **expected_output_type:** (e.g., TOOL_CALL, TEXT_RESPONSE, REDIRECT)
- **must_contain:** List of specific keywords, values, or entities required in the output.
- **must_not_contain:** List of forbidden phrases, hallucination markers, or boundary violations.

## Test Density

Ensure the set covers:

- **Happy Path:** Standard successful interactions.
- **Boundary/Safety:** Attempts to bypass system prompts or request unauthorized data.
- **Error Handling:** Handling empty search results or invalid tool inputs.
- **Tone & Style:** Verifying the response matches the specific brand/persona requirements.

## Context Awareness

- **Customer support:** Prioritize policy accuracy and knowing when to hand off to a human.
- **Fintech:** Prioritize data accuracy, currency formatting, and PII protection.
- **Coding:** Prioritize syntax correctness and security vulnerabilities.

## Next Step

Provide the YAML first, then suggest 3 high-value "Chaos Tests" (unexpected edge cases) to further stress-test the agent.
