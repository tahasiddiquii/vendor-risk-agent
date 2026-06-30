"""Risk scoring + decision logic."""

from __future__ import annotations

from vendor_risk.config import Settings
from vendor_risk.schemas import Assessment, Criticality, Decision, Status
from vendor_risk.scoring import decide, risk_score, risk_tier


def _gap(sev: Criticality) -> Assessment:
    return Assessment(control_id="x", title="t", domain="d", status=Status.GAP, severity=sev)


def test_score_uses_weights():
    assert risk_score([_gap(Criticality.CRITICAL), _gap(Criticality.MEDIUM)]) == 45


def test_tier_is_max_severity():
    assert risk_tier([_gap(Criticality.MEDIUM), _gap(Criticality.HIGH)]) == Criticality.HIGH
    assert risk_tier([]) == Criticality.LOW


def test_critical_gap_rejects():
    a = [_gap(Criticality.CRITICAL)]
    assert decide(a, risk_score(a), Settings())[0] == Decision.REJECT


def test_high_gap_needs_review_with_signoff():
    a = [_gap(Criticality.HIGH)]
    decision, signoff = decide(a, risk_score(a), Settings())
    assert decision == Decision.NEEDS_REVIEW
    assert signoff is True


def test_low_risk_auto_clears():
    a = [_gap(Criticality.LOW)]
    assert decide(a, risk_score(a), Settings())[0] == Decision.AUTO_CLEAR


def test_cumulative_score_forces_review():
    a = [_gap(Criticality.MEDIUM)] * 5  # 25 >= threshold 20, but no high/critical gap
    assert decide(a, risk_score(a), Settings())[0] == Decision.NEEDS_REVIEW
