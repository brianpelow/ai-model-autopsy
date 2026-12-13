"""The autopsy orchestrator.

This is the agentic core, but note carefully what the agent does and does not
do. It does NOT decide which failure classes apply or what the replay verdict
is -- that is the deterministic analyzer's job, already done before the agent
runs. The agent writes the narrative: the investigative prose, the executive
framing, the recommendations, grounded in and constrained by the structural
analysis it is handed.

This is the tool's thesis in its own construction. An LLM writes prose; it never
creates, removes, or reweights a finding. So the autopsy is trustworthy even
when the free model behind it is mediocre, and it still produces a complete
structural report when the model is entirely unavailable.

Every run emits a decision record capturing the incident, the deterministic
analysis, which model produced the narrative (if any), and whether the run
degraded. The tool that investigates unreplayable failures is itself replayable.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime

from autopsy.analyzer import analyze
from autopsy.llm import LLMClient, LLMResult
from autopsy.models import Analysis, Incident


def _now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


SYSTEM_PROMPT = (
    "You are a governance post-mortem investigator. You are given an AI incident "
    "and a completed structural analysis: the governance failure classes that "
    "apply, the controls that would have helped, and a replay verdict. Your job "
    "is to write a clear, sober executive narrative of the post-mortem. "
    "Do not invent new failure classes or contradict the analysis you are given; "
    "the structural conclusions are fixed. Write in plain, direct prose. Explain "
    "what happened, why the identified controls would have changed the outcome, "
    "and what an organization should take away. Avoid hype and avoid blame."
)


def _build_user_prompt(incident: Incident, analysis: Analysis) -> str:
    findings_text = "\n".join(
        f"- {f.failure_class.value}: {f.rationale} "
        f"(control: {f.control_that_would_have_helped})"
        for f in analysis.findings
    )
    return (
        f"INCIDENT: {incident.title}\n"
        f"Domain: {incident.domain}\n"
        f"Summary: {incident.summary}\n"
        f"What the model did: {incident.what_the_model_did}\n"
        f"Observable harm: {incident.observable_harm}\n\n"
        f"STRUCTURAL ANALYSIS (fixed, do not contradict):\n"
        f"Replay verdict: {analysis.replay_verdict.value} -- {analysis.replay_rationale}\n"
        f"Findings:\n{findings_text}\n\n"
        f"Write the post-mortem narrative."
    )


@dataclass
class Autopsy:
    """The complete autopsy: deterministic analysis plus optional narrative."""

    incident: Incident
    analysis: Analysis
    narrative: str = ""
    model_used: str = ""
    model_requested: str = ""
    degraded: bool = False
    generated_at: str = field(default_factory=_now)

    @property
    def has_narrative(self) -> bool:
        return bool(self.narrative)

    def decision_record(self) -> dict:
        """A replayable record of how this autopsy was produced."""
        body = {
            "incident_id": self.incident.incident_id,
            "generated_at": self.generated_at,
            "input_signals": self.incident.signal_summary(),
            "analysis": self.analysis.to_dict(),
            "narrative_model": self.model_used or "(none -- deterministic only)",
            "narrative_model_requested": self.model_requested or None,
            "degraded": self.degraded,
        }
        canonical = json.dumps(body, sort_keys=True, separators=(",", ":"))
        body["content_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return body


def investigate(incident: Incident, llm: LLMClient | None = None) -> Autopsy:
    """Run a full autopsy.

    The deterministic analysis always runs. The narrative is attempted only if
    an LLM client is provided and available; if it fails or is absent, the
    autopsy is still complete and simply marked as having no narrative.
    """
    analysis = analyze(incident)

    autopsy = Autopsy(incident=incident, analysis=analysis)

    if llm is not None and llm.available():
        result: LLMResult | None = llm.generate(
            system=SYSTEM_PROMPT,
            user=_build_user_prompt(incident, analysis),
        )
        if result is not None:
            autopsy.narrative = result.text
            autopsy.model_used = result.model_used
            autopsy.model_requested = result.model_requested
            autopsy.degraded = result.degraded
        else:
            autopsy.degraded = True  # LLM was available but every model failed

    return autopsy