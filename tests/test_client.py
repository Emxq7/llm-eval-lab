import json
import unittest

from llm_eval_lab.client import ChatCompletionsClient, ModelAPIError


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class ClientTests(unittest.TestCase):
    def test_parses_chat_completion_and_usage(self):
        captured = {}

        def transport(request, timeout):
            captured["url"] = request.full_url
            captured["timeout"] = timeout
            captured["body"] = json.loads(request.data.decode("utf-8"))
            return FakeResponse({
                "model": "mock-model",
                "choices": [{"message": {"content": "A concise answer."}}],
                "usage": {"prompt_tokens": 4, "completion_tokens": 3},
            })

        client = ChatCompletionsClient(
            model="mock-model", api_key="test-secret", transport=transport
        )
        result = client.complete("Question?")
        self.assertEqual(result.text, "A concise answer.")
        self.assertEqual(result.prompt_tokens, 4)
        self.assertEqual(captured["url"], "https://api.openai.com/v1/chat/completions")
        self.assertEqual(captured["body"]["model"], "mock-model")
        self.assertNotIn("test-secret", json.dumps(captured["body"]))

    def test_requires_api_key(self):
        client = ChatCompletionsClient(model="mock-model", api_key="")
        with self.assertRaisesRegex(ModelAPIError, "No API key"):
            client.complete("Question?")

    def test_rejects_invalid_configuration(self):
        with self.assertRaises(ValueError):
            ChatCompletionsClient(model="", api_key="x")
        with self.assertRaises(ValueError):
            ChatCompletionsClient(model="x", api_key="x", timeout=0)


if __name__ == "__main__":
    unittest.main()
