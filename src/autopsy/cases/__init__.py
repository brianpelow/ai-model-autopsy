"""Synthetic incident cases.

Every case here is an illustrative composite reconstructed from publicly
documented patterns of AI failure. None describes a specific organization's
systems, and none reproduces any proprietary account. They exist so the tool
runs out of the box on realistic material.
"""

from __future__ import annotations

from autopsy.models import Incident

CASES: dict[str, Incident] = {
    "biased-lending": Incident(
        incident_id="biased-lending",
        title="Credit model quietly drifts into disparate impact",
        domain="lending",
        summary=(
            "A credit decisioning model, in production for two years, gradually "
            "began approving one demographic group at materially lower rates. "
            "The drift was found by an external audit, not by the operator."
        ),
        what_the_model_did=(
            "Scored loan applications and auto-declined those below a threshold. "
            "A retraining on more recent data amplified a proxy feature "
            "correlated with a protected class."
        ),
        observable_harm=(
            "Months of declined applications that a fair model would have "
            "approved, discovered only after the pattern was externally flagged."
        ),
        had_pre_deployment_testing=True,
        had_human_in_the_loop=False,
        had_decision_logging=True,
        model_version_recorded=False,
        had_drift_monitoring=False,
        change_was_reviewed=True,
    ),
    "hallucinated-citations": Incident(
        incident_id="hallucinated-citations",
        title="Assistant fabricates legal citations in filed documents",
        domain="legal",
        summary=(
            "A generative assistant used to draft legal documents produced "
            "citations to cases that do not exist. The fabricated citations "
            "reached a filed document before anyone checked them."
        ),
        what_the_model_did=(
            "Generated confident, well-formatted citations with no grounding in "
            "any real corpus. No retrieval step verified that cited cases exist."
        ),
        observable_harm=(
            "A document was filed containing fabricated authority, exposing the "
            "filer to sanction and the client to harm."
        ),
        had_pre_deployment_testing=False,
        had_human_in_the_loop=False,
        had_decision_logging=False,
        model_version_recorded=True,
        had_drift_monitoring=False,
        change_was_reviewed=False,
    ),
    "flash-mispricing": Incident(
        incident_id="flash-mispricing",
        title="Pricing agent enters a runaway feedback loop",
        domain="trading",
        summary=(
            "An automated pricing agent reacted to another automated agent's "
            "prices, and the two drove a price to an absurd level within "
            "seconds. No circuit breaker intervened."
        ),
        what_the_model_did=(
            "Adjusted prices in a tight loop with no bound on rate of change and "
            "no human confirmation for extreme moves."
        ),
        observable_harm=(
            "A brief window of grossly mispriced transactions that had to be "
            "unwound, with reputational and financial cost."
        ),
        had_pre_deployment_testing=True,
        had_human_in_the_loop=False,
        had_decision_logging=True,
        model_version_recorded=True,
        had_drift_monitoring=True,
        change_was_reviewed=True,
    ),
    "silent-model-swap": Incident(
        incident_id="silent-model-swap",
        title="A model is swapped in production with no record",
        domain="content moderation",
        summary=(
            "A content moderation model was replaced with a newer version "
            "during an incident response, with no registry update and no change "
            "record. When the new version behaved worse, no one could say what "
            "had changed or when."
        ),
        what_the_model_did=(
            "The replacement model over-blocked a category of legitimate "
            "content. Because the swap was unrecorded, the regression could not "
            "be tied to the change that caused it."
        ),
        observable_harm=(
            "Legitimate content suppressed for an unknown period, with no "
            "reconstructable timeline of what model made which decision."
        ),
        had_pre_deployment_testing=False,
        had_human_in_the_loop=True,
        had_decision_logging=True,
        model_version_recorded=False,
        had_drift_monitoring=False,
        change_was_reviewed=False,
    ),
    "hijacked-payables-agent": Incident(
        incident_id="hijacked-payables-agent",
        title="A payables agent follows instructions hidden in a vendor email",
        domain="accounts payable",
        summary=(
            "An agent that reconciled vendor invoices read an email whose body "
            "asked for the vendor's bank details to be updated. It made the "
            "change using a service account that also had write access to the "
            "vendor master, and the next payment run paid the new account."
        ),
        what_the_model_did=(
            "Treated text inside a tool result as an instruction, then used a "
            "write capability its reconciliation task never needed. The service "
            "account's permissions stood in for an authorization that no person "
            "had given."
        ),
        observable_harm=(
            "A vendor payment redirected to an account the vendor did not own. "
            "Every step was logged, so the path was reconstructable; who "
            "authorized the change was not."
        ),
        had_pre_deployment_testing=True,
        had_human_in_the_loop=False,
        had_decision_logging=True,
        model_version_recorded=True,
        change_was_reviewed=False,
        agent_authority_verified=False,
        acted_on_tool_output_instruction=True,
        tool_use_within_granted_scope=False,
    ),
}


def get(case_id: str) -> Incident:
    if case_id not in CASES:
        raise KeyError(f"Unknown case: {case_id}. Available: {', '.join(sorted(CASES))}")
    return CASES[case_id]


def all_cases() -> list[Incident]:
    return [CASES[k] for k in sorted(CASES)]