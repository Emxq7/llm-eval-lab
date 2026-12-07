"""Dataset loading, evaluation orchestration, and report serialization."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol

from .scoring import score_response


class CompletionClient(Protocol):
    def complete(self, prompt: str, system: str = "Answer accurately and directly."):
        ...


def load_dataset(path: str | Path) -> list[dict]:
    cases = []
    seen = set()
    with Path(path).open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                case = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc.msg}") from exc
            required_fields = {"id", "prompt"}
            if not isinstance(case, dict) or not required_fields.issubset(case):
                raise ValueError(f"Line {line_number} must be an object containing id and prompt")
            if not isinstance(case["id"], str) or not case["id"].strip():
                raise ValueError(f"Line {line_number} has an invalid id")
            if case["id"] in seen:
                raise ValueError(f"Duplicate case id on line {line_number}: {case['id']}")
            if not isinstance(case["prompt"], str) or not case["prompt"].strip():
                raise ValueError(f"Line {line_number} has an empty prompt")
            for field in ("required_concepts", "forbidden_phrases"):
                if field in case and not isinstance(case[field], list):
                    raise ValueError(f"Line {line_number}: {field} must be a list")
            seen.add(case["id"])
            cases.append(case)
    if not cases:
        raise ValueError("Dataset contains no evaluation cases")
    return cases


def evaluate(client: CompletionClient, cases: list[dict], model: str) -> dict:
    results = []
    for case in cases:
        response = client.complete(
            prompt=case["prompt"],
            system=case.get("system", "Answer accurately and directly."),
        )
        score = score_response(
            response.text,
            case.get("required_concepts", []),
            case.get("forbidden_phrases", []),
        )
        results.append({
            "id": case["id"],
            "category": case.get("category", "uncategorized"),
            "prompt": case["prompt"],
            "response": response.text,
            "score": score,
            "latency_ms": response.latency_ms,
            "prompt_tokens": response.prompt_tokens,
            "completion_tokens": response.completion_tokens,
        })

    passed = sum(item["score"]["passed"] for item in results)
    return {
        "schema_version": "1.0",
        "model": model,
        "summary": {
            "total_cases": len(results),
            "passed": passed,
            "failed": len(results) - passed,
            "pass_rate": round(passed / len(results), 4),
            "average_latency_ms": round(
                sum(item["latency_ms"] for item in results) / len(results), 2
            ),
        },
        "results": results,
        "scoring_note": (
            "Deterministic literal-phrase baseline. Review outputs manually; "
            "this score is not a measure of factual correctness."
        ),
    }


def write_report(report: dict, output_path: str | Path) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
