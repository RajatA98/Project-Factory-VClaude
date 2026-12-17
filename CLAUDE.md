# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

The full Project Factory rules and workflow are defined in `.claude/CLAUDE.md`. Claude Code automatically reads that file. This root file serves as a pointer for anyone browsing the repo.

## What This Repo Is

Project Factory is a **skills pipeline repo** for Claude Code. It contains command files and artifact templates that guide a user through turning a raw idea into a shipped product.

## Quick Reference

- **New projects:** `/start-project` (guided workflow from idea to plan)
- **Existing codebases:** `/enhance-project` (audit, gap analysis, and enhancement planning)
- **Global rules:** `.claude/CLAUDE.md`
- **Commands:** `.claude/commands/` (invoke with `/command-name`)
- **Artifacts:** `factory/artifacts/` (pipeline state and outputs)

## Getting Started

Run `/start-project` to begin. It guides you through the entire pipeline automatically with explanations and approval at every step.

Individual phase commands (`/understand`, `/prd`, `/presearch`, `/decide`, `/plan`, `/implement`, `/review`, `/test-qa`, `/ship`) are available for re-running specific phases or advanced use. `/teach`, `/reflect`, and `/interview` can be used at any time for learning.

For existing codebases, run `/enhance-project`. It audits your code, compares it against requirements, and creates a gap-driven plan. `/audit` and `/gaps` can also be run independently.

## Specialized Commands

These are standalone add-ons — they sit outside the gated 9-phase pipeline and read `factory/artifacts/` for grounding when it exists.

- `/arch-docs` — Generate architecture documentation, a decision log, and a privacy analysis from the actual repo

The four eval commands form a 4-stage AI-evals progression, each building on the last:

- `/golden-evals-architect` — Stage 1: a golden eval dataset (ground-truth test cases)
- `/labeled-scenarios` — Stage 2: a labeled scenario coverage map
- `/replay-harness` — Stage 3: a deterministic replay harness
- `/rubric-evals` — Stage 4: LLM-as-judge rubric scoring

## Setup Folder

`setup/` holds the owner's own Claude Code setup, separate from the factory: global rules (`setup/CLAUDE.md`), the owner's own skills (`setup/skills/`), a list of third-party skills and plugins, and three scripts. `~/.claude` links to these files, and `~/.claude/commands/*.md` link to `.claude/commands/`, so editing a file in this repo changes the live setup immediately.

- After changing anything under `setup/` or adding a command: `bash setup/install.sh`, then `bash setup/check.sh`.
- After editing a command: `bash setup/sync-codex.sh`.
- Never add private files to this public repo. `bash setup/check.sh no_private` checks for them.
