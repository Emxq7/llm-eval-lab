import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from llm_eval_lab.client import ModelResponse
from llm_eval_lab.runner import evaluate, load_dataset, write_report


class RunnerTests(unittest.TestCase):
    def test_load_dataset_and_reject_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.jsonl"
            path.write_text('{"id":"a","prompt":"one"}\n{"id":"a","prompt":"two"}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_dataset(path)

    def test_evaluate_and_write_report(self):
        client = Mock()
        client.complete.return_value = ModelResponse(
            text="A dictionary stores key-value pairs.",
            latency_ms=12.5,
            prompt_tokens=10,
            completion_tokens=7,
            model="fake-model",
        )
        report = evaluate(
            client,
            [{"id": "py-1", "prompt": "What is a dictionary?", "required_concepts": ["key-value"]}],
            model="fake-model",
        )
        self.assertEqual(report["summary"]["passed"], 1)
        self.assertEqual(report["summary"]["pass_rate"], 1.0)
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "nested" / "report.json"
            write_report(report, target)
            loaded = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(loaded["results"][0]["id"], "py-1")


if __name__ == "__main__":
    unittest.main()
