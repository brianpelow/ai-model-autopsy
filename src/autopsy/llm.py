"""The LLM provider layer.

Free models are unreliable in two ways this layer must handle: they rate-limit
(HTTP 429), and they disappear without warning (a model that was free last week
returns an error this week). So the design assumption is that any single model
may fail, and the layer degrades rather than crashes.

Strategy:
  1. Try each model in a fallback chain in order.
  2. On 429 or provider error, move to the next model.
  3. If every model fails, return None. The caller must treat narrative as
     optional and still produce the deterministic analysis.

The API key is read from the environment, never hard-coded. Tests never call
this module against the network; they inject a fake client.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Ordered fallback chain. Named free models were withdrawn without notice in
# 2026, so the default is OpenRouter's free router. It resolves to a different
# model per request, which is why every result records the model the provider
# reports it actually used, not only the alias requested.
DEFAULT_MODEL_CHAIN: tuple[str, ...] = ("openrouter/free",)


@dataclass
class LLMResult:
    """The outcome of a generation attempt."""

    text: str
    model_used: str  # the model the provider reports it resolved to
    attempts: int
    model_requested: str = ""
    degraded: bool = False  # True if we fell back or failed entirely


class LLMUnavailable(Exception):
    """Raised only when the caller explicitly requires narrative and none is available."""


def _strip_think(text: str) -> str:
    """Some free models emit <think>...</think> reasoning blocks. Strip them."""
    import re

    return re.sub(r"<think>[\s\S]*?</think>", "", text).strip()


class LLMClient:
    """Calls OpenRouter with a fallback chain. Network access is isolated here."""

    def __init__(
        self,
        model_chain: tuple[str, ...] = DEFAULT_MODEL_CHAIN,
        api_key: str | None = None,
        timeout: float = 60.0,
        http_client: object | None = None,
    ) -> None:
        self._chain = model_chain
        self._api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        self._timeout = timeout
        self._http = http_client  # injectable for tests

    def available(self) -> bool:
        return bool(self._api_key) or self._http is not None

    def generate(self, system: str, user: str) -> LLMResult | None:
        """Try each model in turn. Return the first success, or None if all fail."""
        if not self.available():
            return None

        attempts = 0
        for index, model in enumerate(self._chain):
            attempts += 1
            try:
                text, resolved = self._call(model, system, user)
                if text:
                    return LLMResult(
                        text=_strip_think(text),
                        model_used=resolved or model,
                        attempts=attempts,
                        degraded=index > 0,
                        model_requested=model,
                    )
            except Exception:
                # Rate limit, provider error, model gone -- try the next one.
                continue

        return None

    def _call(self, model: str, system: str, user: str) -> tuple[str, str]:
        """Return the generated text and the model the provider resolved to."""
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "transforms": ["middle-out"],
        }
        headers = {"Authorization": f"Bearer {self._api_key}"}

        if self._http is not None:
            data = self._http.post(OPENROUTER_URL, json=payload, headers=headers)
        else:
            with httpx.Client(timeout=self._timeout) as client:
                resp = client.post(OPENROUTER_URL, json=payload, headers=headers)
                resp.raise_for_status()
                data = resp.json()

        return data["choices"][0]["message"]["content"], data.get("model", "")