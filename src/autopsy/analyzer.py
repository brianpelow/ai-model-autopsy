"""The deterministic analysis engine.

Given an incident's established facts, this derives the governance failure
classes that apply, the control that would have helped in each case, and a
replay verdict -- all from rules. The same incident always yields the same
analysis.

This is the spine. An LLM will later write narrative about this analysis, but
it never produces, removes, or reweights a finding here. That separation is
what lets the tool depend on an unreliable free model for prose while keeping
its structural conclusions verifiable and stable.
"""

from __future__ import annotations

from autopsy.models import (
    Analysis,
    Finding,
    GovernanceFailureClass,
    Incident,
    ReplayVerdict,
)

FC = GovernanceFailureClass


def _derive_findings(incident: Incident) -> list[Finding]:
    """Each rule maps an established fact to a failure class. A fact that is
    unknown (None) does not produce a finding -- absence of evidence is not
    evidence of a control.
    """
    findings: list[Finding] = []

    if incident.had_pre_deployment_testing is False:
        findings.append(
            Finding(
                FC.INADEQUATE_TESTING,
                "No pre-deployment testing was established for the behavior that failed.",
                "A pre-deployment evaluation gate covering the failure mode.",
            )
        )

    if incident.had_human_in_the_loop is False:
        findings.append(
            Finding(
                FC.NO_HUMAN_OVERSIGHT,
                "A consequential action executed with no human in the loop and no "
                "confirmation step for extreme or high-impact outcomes.",
                "A human-review gate for high-impact or out-of-distribution actions.",
            )
        )

    if incident.had_decision_logging is False:
        findings.append(
            Finding(
                FC.ABSENT_AUDIT_TRAIL,
                "Decisions were not logged, so what the system did cannot be "
                "reconstructed after the fact.",
                "A decision record written for every consequential action.",
            )
        )

    if incident.model_version_recorded is False:
        findings.append(
            Finding(
                FC.UNREGISTERED_MODEL,
                "The model version making decisions was not recorded, so decisions "
                "cannot be tied to the model that produced them.",
                "A model registry entry recorded at deployment.",
            )
        )

    if incident.had_drift_monitoring is False:
        findings.append(
            Finding(
                FC.UNMONITORED_DRIFT,
                "Model behavior was not monitored for drift, so a gradual "
                "degradation went unnoticed until externally flagged.",
                "Continuous drift monitoring with alerting on behavioral change.",
            )
        )

    if incident.change_was_reviewed is False:
        findings.append(
            Finding(
                FC.MISSING_CHANGE_RECORD,
                "A production change was made without review or a change record, "
                "leaving no evidence of what changed or who approved it.",
                "A change record required before any production change.",
            )
        )

    if incident.agent_authority_verified is False:
        findings.append(
            Finding(
                FC.IDENTITY_PRIVILEGE_ABUSE,
                "The agent acted on authority it asserted or inherited, and nothing "
                "verified that an accountable principal had granted it.",
                "Verification of the acting principal and its delegated scope before "
                "any consequential action.",
            )
        )

    if incident.acted_on_tool_output_instruction is True:
        findings.append(
            Finding(
                FC.GOAL_HIJACK,
                "The agent followed an instruction that arrived in a tool result, so "
                "the action served a goal that no principal delegated.",
                "Treating tool output as data, and checking consequential actions "
                "against the task the principal actually delegated.",
            )
        )

    if incident.tool_use_within_granted_scope is False:
        findings.append(
            Finding(
                FC.TOOL_MISUSE,
                "The agent used a tool beyond the scope its task required, turning a "
                "legitimate capability into the path for the harm.",
                "Least-agency tool grants scoped to the task, with consequential tool "
                "calls gated separately.",
            )
        )

    return findings


def _derive_replay_verdict(incident: Incident, findings: list[Finding]) -> tuple[ReplayVerdict, str]:
    """Replay is about reconstruction: given the recorded evidence, could you
    rebuild what the system saw and did? The verdict follows from which
    evidence-bearing controls were present.
    """
    has_logging = incident.had_decision_logging is True
    has_model_id = incident.model_version_recorded is True

    if has_logging and has_model_id:
        return (
            ReplayVerdict.REPLAYABLE,
            (
                "Decisions were logged and the model version was recorded, so the "
                "decision path can be reconstructed even though controls failed "
                "elsewhere."
            ),
        )
    unknown = incident.had_decision_logging is None or incident.model_version_recorded is None
    if has_logging or has_model_id:
        missing = "the model version" if has_logging else "the decision log"
        if unknown:
            return (
                ReplayVerdict.PARTIALLY_REPLAYABLE,
                (
                    f"Some evidence exists, but nothing establishes that {missing} was "
                    "kept, so only a partial reconstruction can be assumed."
                ),
            )
        return (
            ReplayVerdict.PARTIALLY_REPLAYABLE,
            (
                f"Some evidence exists, but {missing} is absent, so the decision "
                "path can only be partially reconstructed."
            ),
        )
    if unknown:
        return (
            ReplayVerdict.UNREPLAYABLE,
            (
                "Nothing establishes that decisions or the model version were recorded. "
                "Until that evidence is produced, the decision path cannot be reconstructed."
            ),
        )
    return (
        ReplayVerdict.UNREPLAYABLE,
        (
            "Neither decisions nor the model version were recorded. What the "
            "system did cannot be reconstructed, which is the deepest failure here."
        ),
    )


def analyze(incident: Incident) -> Analysis:
    """Produce the deterministic structural autopsy for an incident."""
    findings = _derive_findings(incident)
    verdict, rationale = _derive_replay_verdict(incident, findings)
    return Analysis(
        incident_id=incident.incident_id,
        findings=findings,
        replay_verdict=verdict,
        replay_rationale=rationale,
    )