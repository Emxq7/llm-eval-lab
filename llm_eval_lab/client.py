"""Minimal OpenAI-compatible chat-completions client."""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ModelAPIError(RuntimeError):
    """Raised when the model provider returns an unusable response."""


@dataclass
class ModelResponse:
    text: str
    latency_ms: float
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    model: str | None = None


class ChatCompletionsClient:
    def __init__(
        self,
        model: str,
        base_url: str = "https://api.openai.com/v1",
        api_key: str | None = None,
        timeout: int = 45,
        temperature: float = 0.0,
        transport: Callable = urlopen,
    ):
        if not model.strip():
            raise ValueError("model must not be empty")
        if timeout < 1:
            raise ValueError("timeout must be positive")
        if not 0 <= temperature <= 2:
            raise ValueError("temperature must be between 0 and 2")
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key if api_key is not None else os.getenv("OPENAI_API_KEY")
        self.timeout = timeout
        self.temperature = temperature
        self.transport = transport

    def complete(self, prompt: str, system: str = "Answer accurately and directly.") -> ModelResponse:
        if not self.api_key:
            raise ModelAPIError(
                "No API key found. Set OPENAI_API_KEY or pass an explicit key."
            )
        payload = {
            "model": self.model,
            "temperature": self.temperature,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        }
        request = Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "llm-eval-lab/0.1.0",
            },
            method="POST",
        )
        started = time.perf_counter()
        try:
            with self.transport(request, timeout=self.timeout) as response:
                raw = response.read().decode("utf-8")
            data = json.loads(raw)
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise ModelAPIError(f"Provider HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise ModelAPIError(f"Provider connection failed: {exc.reason}") from exc
        except (TimeoutError, OSError) as exc:
            raise ModelAPIError(f"Provider request failed: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise ModelAPIError("Provider returned invalid JSON") from exc

        elapsed = (time.perf_counter() - started) * 1000
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ModelAPIError("Provider response is missing choices[0].message.content") from exc
        if not isinstance(text, str):
            raise ModelAPIError("Provider response content is not text")

        usage = data.get("usage") or {}
        return ModelResponse(
            text=text,
            latency_ms=round(elapsed, 2),
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            model=data.get("model", self.model),
        )
