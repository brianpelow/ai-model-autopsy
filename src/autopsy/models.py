"""Domain models for an AI incident and its autopsy.

The separation here is deliberate and is the design principle of the whole
tool: an Incident and its deterministic Analysis are structured data derived
from rules. The narrative an LLM writes about them is a separate field that
never feeds back into the structural conclusions. The model can be wrong,
slow, or absent, and the structural autopsy still stands.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class GovernanceFailureClass(str, Enum):
    """The failure taxonomy, shared with the governance portfolio.

    These mirror the classes the chaos engine injects and the gateway blocks,
    so an autopsy speaks the same language as the enforcement tools.
    """

    UNAUTHORIZED_DEPLOYMENT = "unauthorized_deployment"
    MISSING_CHANGE_RECORD = "missing_change_record"
    UNREGISTERED_MODEL = "unregistered_model"
    ABSENT_AUDIT_TRAIL = "absent_audit_trail"
    DISABLED_CONTROL = "disabled_control"
    INADEQUATE_TESTING = "inadequate_testing"
    NO_HUMAN_OVERSIGHT = "no_human_oversight"
    UNMONITORED_DRIFT = "unmonitored_drift"
    # Agentic failure classes, from the OWASP Top 10 for Agentic Applications.
    GOAL_HIJACK = "goal_hijack"
    TOOL_MISUSE = "tool_misuse"
    IDENTITY_PRIVILEGE_ABUSE = "identity_privilege_abuse"


# External taxonomy entries for the agentic classes.
OWASP_AGENTIC: dict[GovernanceFailureClass, str] = {
    GovernanceFailureClass.GOAL_HIJACK: "OWASP ASI01 Agent Goal Hijack",
    GovernanceFailureClass.TOOL_MISUSE: "OWASP ASI02 Tool Misuse and Exploitation",
    GovernanceFailureClass.IDENTITY_PRIVILEGE_ABUSE: "OWASP ASI03 Identity and Privilege Abuse",
}


class ReplayVerdict(str, Enum):
    """Could this decision have been reconstructed after the fact?"""

    REPLAYABLE = "replayable"
    PARTIALLY_REPLAYABLE = "partially_replayable"
    UNREPLAYABLE = "unreplayable"


@dataclass(frozen=True)
class Incident:
    """A described AI failure to investigate.

    Fields are the facts an investigator would establish before analysis. The
    synthetic cases that ship with this tool are illustrative composites
    reconstructed from public patterns, not accounts of any specific
    organization's systems.
    """

    incident_id: str
    title: str
    domain: str  # e.g. lending, content moderation, trading, healthcare
    summary: str
    what_the_model_did: str
    observable_harm: str
    # Signals the deterministic mapper reads. Each is a fact about the incident
    # that a failure class keys off. Absent facts are unknowns, not negatives.
    had_pre_deployment_testing: bool | None = None
    had_human_in_the_loop: bool | None = None
    had_decision_logging: bool | None = None
    model_version_recorded: bool | None = None
    had_drift_monitoring: bool | None = None
    change_was_reviewed: bool | None = None
    # Agentic signals. Leave None for incidents that did not involve an agent.
    agent_authority_verified: bool | None = None
    acted_on_tool_output_instruction: bool | None = None
    tool_use_within_granted_scope: bool | None = None

    def signal_summary(self) -> dict:
        return {
            "had_pre_deployment_testing": self.had_pre_deployment_testing,
            "had_human_in_the_loop": self.had_human_in_the_loop,
            "had_decision_logging": self.had_decision_logging,
            "model_version_recorded": self.model_version_recorded,
            "had_drift_monitoring": self.had_drift_monitoring,
            "change_was_reviewed": self.change_was_reviewed,
            "agent_authority_verified": self.agent_authority_verified,
            "acted_on_tool_output_instruction": self.acted_on_tool_output_instruction,
            "tool_use_within_granted_scope": self.tool_use_within_granted_scope,
        }


@dataclass(frozen=True)
class Finding:
    """One deterministic conclusion: a failure class that applies, and why."""

    failure_class: GovernanceFailureClass
    rationale: str
    control_that_would_have_helped: str

    @property
    def references(self) -> list[str]:
        ref = OWASP_AGENTIC.get(self.failure_class)
        return [ref] if ref else []


@dataclass
class Analysis:
    """The deterministic structural autopsy. No LLM involved in producing this."""

    incident_id: str
    findings: list[Finding] = field(default_factory=list)
    replay_verdict: ReplayVerdict = ReplayVerdict.UNREPLAYABLE
    replay_rationale: str = ""

    @property
    def failure_classes(self) -> list[str]:
        return [f.failure_class.value for f in self.findings]

    def to_dict(self) -> dict:
        return {
            "incident_id": self.incident_id,
            "replay_verdict": self.replay_verdict.value,
            "replay_rationale": self.replay_rationale,
            "findings": [
                {
                    "failure_class": f.failure_class.value,
                    "rationale": f.rationale,
                    "control_that_would_have_helped": f.control_that_would_have_helped,
                    "references": f.references,
                }
                for f in self.findings
            ],
        }