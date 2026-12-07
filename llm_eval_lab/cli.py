"""Command-line interface for LLM Eval Lab."""
from __future__ import annotations

import argparse
import os
import sys

from .client import ChatCompletionsClient, ModelAPIError
from .runner import evaluate, load_dataset, write_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="llm-eval",
        description="Run a transparent baseline evaluation against a chat-completions model.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    run = subparsers.add_parser("run", help="run evaluation cases")
    run.add_argument("--dataset", required=True, help="JSONL evaluation dataset")
    run.add_argument("--model", required=True, help="provider model identifier")
    run.add_argument("--base-url", default=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"))
    run.add_argument("--api-key-env", default="OPENAI_API_KEY", help="environment variable containing API key")
    run.add_argument("--temperature", type=float, default=0.0)
    run.add_argument("--timeout", type=int, default=45)
    run.add_argument("--output", default="reports/latest.json")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        cases = load_dataset(args.dataset)
        client = ChatCompletionsClient(
            model=args.model,
            base_url=args.base_url,
            api_key=os.getenv(args.api_key_env),
            timeout=args.timeout,
            temperature=args.temperature,
        )
        report = evaluate(client, cases, model=args.model)
        write_report(report, args.output)
    except (ValueError, ModelAPIError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    summary = report["summary"]
    print(
        f"Evaluation complete: {summary['passed']}/{summary['total_cases']} passed "
        f"({summary['pass_rate']:.0%}); average latency "
        f"{summary['average_latency_ms']:.1f} ms."
    )
    print(f"Report written to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
