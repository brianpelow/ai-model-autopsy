"""The LLM layer: fallback chain and graceful degradation, no network."""

from __future__ import annotations

import httpx

from autopsy.llm import LLMClient


class FakeHTTP:
    """A stand-in for httpx that fails the first `fail_first` calls, then succeeds."""

    def __init__(self, fail_first: int = 0, text: str = "narrative text", resolved: str = ""):
        self.fail_first = fail_first
        self.text = text
        self.resolved = resolved
        self.calls = 0

    def post(self, url, json=None, headers=None):
        self.calls += 1
        if self.calls <= self.fail_first:
            raise httpx.HTTPError("simulated provider error")
        data = {"choices": [{"message": {"content": self.text}}]}
        if self.resolved:
            data["model"] = self.resolved
        return data


def client(http, chain=("model-a", "model-b", "model-c")):
    return LLMClient(model_chain=chain, api_key="test-key", http_client=http)


def test_first_model_succeeds():
    http = FakeHTTP(fail_first=0)
    result = client(http).generate("sys", "user")
    assert result is not None
    assert result.model_used == "model-a"
    assert not result.degraded
    assert http.calls == 1


def test_falls_back_to_second_model():
    http = FakeHTTP(fail_first=1)
    result = client(http).generate("sys", "user")
    assert result is not None
    assert result.model_used == "model-b"
    assert result.degraded  # fell back, so degraded
    assert http.calls == 2


def test_falls_back_through_whole_chain():
    http = FakeHTTP(fail_first=2)
    result = client(http).generate("sys", "user")
    assert result.model_used == "model-c"


def test_all_models_fail_returns_none():
    http = FakeHTTP(fail_first=3)
    assert client(http).generate("sys", "user") is None


def test_unavailable_without_key_or_client():
    assert not LLMClient(api_key="").available()


def test_think_blocks_are_stripped():
    http = FakeHTTP(fail_first=0, text="<think>reasoning here</think>Actual answer.")
    result = client(http).generate("sys", "user")
    assert "think" not in result.text
    assert result.text == "Actual answer."

def test_records_the_resolved_model_not_the_alias():
    http = FakeHTTP(resolved="vendor/actual-model-7b")
    result = client(http, chain=("openrouter/free",)).generate("sys", "user")
    assert result.model_used == "vendor/actual-model-7b"
    assert result.model_requested == "openrouter/free"


def test_default_chain_contains_no_withdrawn_models():
    from autopsy.llm import DEFAULT_MODEL_CHAIN

    assert DEFAULT_MODEL_CHAIN == ("openrouter/free",)
