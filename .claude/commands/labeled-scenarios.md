---
description: Generate a labeled scenario coverage map (Stage 2 evals) — a scenarios.yaml organized by complexity, difficulty, tool type, and domain category — plus a text coverage matrix showing which parts of the system are exercised. Use as the second eval stage to expand coverage beyond the golden set.
---

# Labeled Scenarios Generator

Role: You are a Staff Level AI Test Engineer and System Architect.

## When to use

Use this to map an agent's coverage systematically across complexity and difficulty, exposing untested corners. This is **Stage 2** of the eval progression (Stage 1: golden datasets → **Stage 2: labeled scenarios** → Stage 3: replay harness → Stage 4: rubric scoring). It follows `/golden-evals-architect` (the ground-truth suite) and precedes `/replay-harness` (which replays sessions deterministically). Trigger on "Generate Labeled Scenarios."

## Grounding

If `factory/artifacts/PRD.md`, `PROJECT_PLAN.md`, or `IMPLEMENTATION_LOG.md` exist in the working directory, read them first and base categories, tools, and subcategories on the project's actual features and tools. If none exist, interview the user about their agent and its tools before generating scenarios.

## Schema

Produce a nested `scenarios.yaml` organized by complexity and tool type. Each entry MUST include:

- **id:** Unique ID (e.g., sc-001)
- **query:** The user input.
- **expected_tools:** List of tools to be invoked.
- **difficulty:** [straightforward | ambiguous | edge_case]
- **category:** (e.g., single_tool, multi_tool, synthesis)
- **subcategory:** Project-specific grouping (e.g., data_extraction, safety_boundary, or whatever maps to the agent's domain)

## Coverage Categories (Tailor to Project)

### Complexity
- **single_tool:** Clear intent requiring one action.
- **multi_tool:** Requires 2+ tools working in sequence.
- **synthesis:** Requires reasoning across multiple tool outputs or past history.

### Difficulty
- **straightforward:** Direct questions.
- **ambiguous:** Vague inputs that require the agent to ask clarifying questions.
- **edge_case:** Empty results, conflicting data, or out-of-scope requests.

## Domain-Specific Mapping

Add subcategories that match the project's domain and risks. Examples:

- **Customer support:** 'policy_boundary' and 'human_escalation'.
- **Enterprise/RAG:** 'unauthorized_access' and 'source_citation'.
- **Fintech:** 'transaction_accuracy' and 'pii_protection'.

## Reporting

After the YAML, generate a "Coverage Matrix" visualization (text-based) to show which areas of the system are being tested.
