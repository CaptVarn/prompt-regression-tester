# Prompt Regression Tester

A lightweight CLI that runs prompt test cases and checks outputs against expected requirements (required phrases, forbidden phrases, length bounds, and regex rules). Generates a JSON report and exits non-zero when regressions are detected.

This repo uses a deterministic **mock runner** by default so it can run offline without paid APIs. The runner abstraction can be swapped for Claude/OpenAI/local models later.

## What This Demonstrates
- AI-adjacent testing and evaluation mindset
- Deterministic regression testing workflow (CI-friendly exit codes)
- Clean test-case specification (JSON suite format)
- Tooling architecture (runner interface)

## Tech Stack
- Python 3 (stdlib only)

## Run
```bash
python3 prompt_regression.py --suite cases/example_cases.json

