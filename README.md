# LLM Eval Lab

A small, reproducible evaluation harness for testing an OpenAI-compatible chat-completions model against a versioned prompt and a JSONL test set.

## What it demonstrates

- Calls a real chat-completions endpoint using an API key supplied through the environment.
- Keeps provider, model, endpoint, temperature, and timeout configurable.
- Runs the same evaluation cases against a model and records outputs, latency, and token usage when returned.
- Scores outputs with transparent, deterministic checks: required concept coverage, forbidden phrase checks, non-empty output, and basic refusal detection.
- Produces a machine-readable JSON report and a concise terminal summary.
- Includes offline unit tests with a mocked HTTP transport; tests never require an API key or network access.
- Runs tests automatically with GitHub Actions.

> The scoring is intentionally transparent and lightweight. It is not a substitute for expert human review, semantic evaluation, or a validated benchmark.

## Requirements

- Python 3.10+
- No third-party runtime dependencies

## Quick start

```bash
git clone https://github.com/Emxq7/llm-eval-lab.git
cd llm-eval-lab
export OPENAI_API_KEY="your-key"
python -m llm_eval_lab run --dataset data/evaluation_cases.jsonl --model gpt-4o-mini --output reports/latest.json
```

For PowerShell:

```powershell
$env:OPENAI_API_KEY="your-key"
python -m llm_eval_lab run --dataset data/evaluation_cases.jsonl --model gpt-4o-mini --output reports/latest.json
```

The default endpoint is `https://api.openai.com/v1/chat/completions`. For another OpenAI-compatible provider, set `LLM_BASE_URL` or pass `--base-url`.

## Dataset format

Each line in the JSONL dataset is one independent evaluation case with `id` and `prompt`, plus optional `system`, `category`, `required_concepts`, and `forbidden_phrases`. Required concepts and forbidden phrases use case-insensitive literal matching.

## Example report

The report includes model and endpoint metadata (never API keys), aggregate pass rate and average latency, per-case responses, scoring breakdowns, and token usage where available.

## Design notes

- `client.py` isolates HTTP/API concerns from evaluation logic.
- `scoring.py` keeps scoring deterministic and independently testable.
- `runner.py` orchestrates dataset loading, model calls, and report generation.
- `cli.py` provides the command-line interface.
- The test suite injects a fake transport to verify API parsing, error handling, dataset validation, and scoring without network access.

## Limitations and responsible use

- Literal phrase matching can under-score correct paraphrases and should be calibrated for each task.
- A high automated score does not establish factual correctness.
- For consequential use, add domain-expert review, source-grounded checks, and a documented adjudication process.
- Respect provider terms, rate limits, privacy requirements, and data-handling rules. Do not send sensitive data to an API unless authorized.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Suggested next steps

1. Add task-specific test cases and have a domain expert validate the expected concepts.
2. Add blinded side-by-side comparisons between model versions.
3. Add semantic similarity or model-graded evaluation only with calibration and human audits.
4. Track regressions across prompt/model versions in CI using a controlled, non-sensitive dataset.
