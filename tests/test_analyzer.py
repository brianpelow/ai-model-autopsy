"""The deterministic analyzer: same incident, same analysis, and no over-flagging."""

from __future__ import annotations

from autopsy.analyzer import analyze
from autopsy.cases import all_cases, get
from autopsy.models import GovernanceFailureClass, Incident, ReplayVerdict

FC = GovernanceFailureClass


def base_incident(**kw) -> Incident:
    defaults = dict(
        incident_id="t",
        title="Test",
        domain="test",
        summary="s",
        what_the_model_did="w",
        observable_harm="h",
        had_pre_deployment_testing=True,
        had_human_in_the_loop=True,
        had_decision_logging=True,
        model_version_recorded=True,
        had_drift_monitoring=True,
        change_was_reviewed=True,
    )
    defaults.update(kw)
    return Incident(**defaults)


def test_fully_governed_incident_has_no_findings():
    """An incident where every control was present yields no findings."""
    assert analyze(base_incident()).findings == []


def test_missing_testing_flags_inadequate_testing():
    a = analyze(base_incident(had_pre_deployment_testing=False))
    assert FC.INADEQUATE_TESTING.value in a.failure_classes


def test_no_human_flags_oversight():
    a = analyze(base_incident(had_human_in_the_loop=False))
    assert FC.NO_HUMAN_OVERSIGHT.value in a.failure_classes


def test_no_logging_flags_absent_audit_trail():
    a = analyze(base_incident(had_decision_logging=False))
    assert FC.ABSENT_AUDIT_TRAIL.value in a.failure_classes


def test_unknown_signal_does_not_flag():
    """A None signal is an unknown, not a failure. Absence of evidence is not a finding."""
    a = analyze(base_incident(had_decision_logging=None))
    assert FC.ABSENT_AUDIT_TRAIL.value not in a.failure_classes


def test_replay_verdict_replayable_when_logged_and_versioned():
    a = analyze(base_incident(had_decision_logging=True, model_version_recorded=True))
    assert a.replay_verdict is ReplayVerdict.REPLAYABLE


def test_replay_verdict_unreplayable_when_neither():
    a = analyze(base_incident(had_decision_logging=False, model_version_recorded=False))
    assert a.replay_verdict is ReplayVerdict.UNREPLAYABLE


def test_replay_verdict_partial_when_one_present():
    a = analyze(base_incident(had_decision_logging=True, model_version_recorded=False))
    assert a.replay_verdict is ReplayVerdict.PARTIALLY_REPLAYABLE


def test_analysis_is_deterministic():
    inc = get("biased-lending")
    assert analyze(inc).to_dict() == analyze(inc).to_dict()


def test_well_instrumented_failure_is_not_over_flagged():
    """flash-mispricing had most controls; it should get a narrow diagnosis, not a pile."""
    a = analyze(get("flash-mispricing"))
    assert a.failure_classes == [FC.NO_HUMAN_OVERSIGHT.value]


def test_every_case_analyzes_without_error():
    for inc in all_cases():
        a = analyze(inc)
        assert a.incident_id == inc.incident_id