"""The orchestrator: deterministic autopsy always complete; narrative optional."""

from __future__ import annotations

from autopsy.agent import investigate
from autopsy.cases import get
from autopsy.llm import LLMClient


class FakeHTTP:
    def __init__(self, text="An executive narrative of the post-mortem."):
        self.text = text

    def post(self, url, json=None, headers=None):
        return {"choices": [{"message": {"content": self.text}}]}


class FailingHTTP:
    def post(self, url, json=None, headers=None):
        raise RuntimeError("all providers down")


def test_autopsy_without_llm_is_still_complete():
    """No LLM: the deterministic analysis must still be fully present."""
    autopsy = investigate(get("biased-lending"), llm=None)
    assert autopsy.analysis.findings
    assert not autopsy.has_narrative
    assert autopsy.model_used == ""


def test_autopsy_with_llm_gets_narrative():
    llm = LLMClient(api_key="k", http_client=FakeHTTP())
    autopsy = investigate(get("biased-lending"), llm=llm)
    assert autopsy.has_narrative
    assert "narrative" in autopsy.narrative.lower()


def test_autopsy_degrades_when_all_models_fail():
    """LLM present but every model fails: analysis stands, degraded flag set."""
    llm = LLMClient(api_key="k", http_client=FailingHTTP())
    autopsy = investigate(get("biased-lending"), llm=llm)
    assert autopsy.analysis.findings          # structural autopsy intact
    assert not autopsy.has_narrative          # no prose
    assert autopsy.degraded                   # but honestly marked


def test_decision_record_has_hash_and_signals():
    autopsy = investigate(get("silent-model-swap"), llm=None)
    record = autopsy.decision_record()
    assert "content_hash" in record
    assert record["input_signals"] == get("silent-model-swap").signal_summary()
    assert record["analysis"]["incident_id"] == "silent-model-swap"


def test_decision_record_hash_is_stable():
    a = investigate(get("biased-lending"), llm=None)
    # Same incident, same signals -> same record body (timestamps aside).
    r1 = a.decision_record()
    r2 = a.decision_record()
    assert r1["content_hash"] == r2["content_hash"]