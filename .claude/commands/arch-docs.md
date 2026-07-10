---
description: Generate and maintain architecture documentation for any codebase — an ARCHITECTURE.md overview with a Mermaid pipeline diagram, a chronological DECISION_LOG.md, a PRIVACY.md analysis, and observability guidance — derived from the actual repo. Use to document system design, decisions, and data handling.
---

# Universal AI Engineering & Architecture Documentation Skill

## When to use

Use this standalone command to produce or refresh architecture docs, a decision log, and a privacy analysis for the current project. It works for any codebase and is not tied to the 9-phase pipeline, though it will read pipeline artifacts when they exist.

## Grounding

If `factory/artifacts/PRD.md`, `PROJECT_PLAN.md`, or `IMPLEMENTATION_LOG.md` exist in the working directory, read them first and align the docs with the project's stated requirements and recorded decisions. Otherwise, derive everything from the codebase itself and interview the user to fill gaps.

## System Analysis
Scan the repository to map core modules, data flows, and API boundaries.

## Documentation Generation

### DECISION_LOG.md
Maintain a chronological record of technical pivots. Document the "Why" for every major choice (e.g., choosing a local-first tracing tool over a cloud-based alternative). Pull decisions from `factory/artifacts/LOCKED_DECISIONS.md` when it exists.

### ARCHITECTURE.md
Generate a high-level technical overview including a Mermaid.js diagram of the processing pipeline.

### PRIVACY.md
Automatically update privacy analysis if new data types (video, audio, PII) are tracked, ensuring alignment with consent and retention standards.

## Observability Sync
Ensure significant AI-driven events are logged as spans with metadata (e.g., latency in ms, and any accuracy or trigger signals the system cares about).

## Project-Specific Calibration
Derive the concrete structure and targets from the actual codebase and `factory/artifacts/` rather than assuming a fixed template:

- **Modular Structure:** Document the modules that actually exist in the repo (their names, responsibilities, and boundaries).
- **Performance Baseline:** Record the latency/throughput targets the project defines (in its PRD, plan, or config), not invented numbers.
- **Accuracy Calibration:** Capture whatever quality or accuracy targets the project has set for its AI outputs.
- **Resilience:** Where relevant, document how the system handles degraded conditions (missing data, network jitter, resource pressure) and suggest a script to simulate them.
