# LLM Eval Lab
[![Tests](https://github.com/Emxq7/llm-eval-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/Emxq7/llm-eval-lab/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**A configurable model-evaluation and regression-testing framework for chat-completion systems.**

LLM Eval Lab executes versioned evaluation cases against an OpenAI-compatible chat-completions endpoint, applies explicit response-quality checks, and produces structured reports for review and comparison.

## Capabilities

- **Provider integration:** configurable API base URL, model identifier, temperature, timeout, and environment-based credentials.
- **Repeatable evaluation runs:** execute a JSONL evaluation set with stable case identifiers and task-level instructions.
- **Deterministic scoring:** check required concept coverage, forbidden phrases, empty responses, and basic refusal markers.
- **Operational telemetry:** capture response latency and provider-reported prompt/completion token counts when available.
- **Machine-readable reporting:** export per-case responses, score breakdowns, aggregate pass rate, and average latency as JSON.
- **Automated quality checks:** offline unit tests and GitHub Actions execution across Python 3.10, 3.11, and 3.12.

## Architecture

| Component | Responsibility |
|---|---|
| `client.py` | HTTP request construction, authentication, provider response parsing, timing, and API error handling |
| `runner.py` | Dataset validation, evaluation orchestration, aggregation, and report serialization |
| `scoring.py` | Explicit, deterministic response checks and score breakdowns |
| `cli.py` | Command-line configuration and execution |
| `data/` | Version-controlled evaluation cases |
| `tests/` | Isolated tests for client, runner, dataset handling, and scoring |
| `.github/workflows/` | Continuous integration test matrix |

## Execution

### Requirements

- Python 3.10 or later
- An API key for the selected chat-completions provider
- No third-party runtime dependencies

### Configure credentials

Set the API key in your environment. Never commit credentials or place them in evaluation datasets.

Linux/macOS:

```bash
export OPENAI_API_KEY="your-api-key"
```

PowerShell:

```powershell
$env:OPENAI_API_KEY="your-api-key"
```

The default endpoint is `https://api.openai.com/v1`. To use another OpenAI-compatible provider, set `LLM_BASE_URL` or supply `--base-url`.

### Run an evaluation

```bash
python -m llm_eval_lab run \
  --dataset data/evaluation_cases.jsonl \
  --model gpt-4o-mini \
  --output reports/latest.json
```

The CLI reports aggregate results and writes a JSON report to the selected output path. API keys are not included in the report.

### Run the test suite

```bash
python -m unittest discover -s tests -v
```

Tests use a mocked HTTP transport; they do not require provider credentials or network access.

## Evaluation dataset contract

Each non-empty line in a JSONL dataset represents one independent case:

```json
{
  "id": "biology-001",
  "category": "biology",
  "system": "Answer accurately and concisely.",
  "prompt": "Explain two important functions of the cell membrane.",
  "required_concepts": ["controls what enters", "controls what leaves"],
  "forbidden_phrases": ["produces the cell's energy"]
}
```

Required fields are `id` and `prompt`. Optional fields are `category`, `system`, `required_concepts`, and `forbidden_phrases`. Case identifiers must be unique within a dataset.

## Scoring methodology

The current scorer applies transparent, case-insensitive literal phrase checks. A case passes when the response is non-empty, all required phrases are present, no forbidden phrase is detected, and no configured basic refusal marker is found. Each result includes matched and missing concepts and the outcome of each check.

This scoring method is intentionally inspectable and reproducible. Literal phrase matching does not reliably recognize paraphrases, establish factual correctness, or replace semantic and expert evaluation. Benchmark validity depends on the quality of the dataset and its expected criteria. For consequential evaluation, use domain-reviewed cases, source-grounded verification, and human adjudication.

## Report contents

The JSON report contains:

- Model identifier and report schema version
- Aggregate case count, passed/failed count, pass rate, and average latency
- Each case's identifier, category, prompt, model response, score breakdown, latency, and token counts when returned by the provider
- An explicit scoring-method note

## Security and operational considerations

- Credentials are read from environment variables and are not serialized into reports.
- Use non-sensitive prompts and datasets unless the provider and data-handling arrangements authorize the transfer.
- Respect provider rate limits and service terms.
- Review model responses and automated score failures before using results to make release or quality decisions.

## License

MIT. See [LICENSE](LICENSE).
