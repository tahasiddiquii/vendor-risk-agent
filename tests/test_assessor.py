"""Control assessor logic."""

from __future__ import annotations

from vendor_risk.assessor import evaluate
from vendor_risk.schemas import Criticality, PolicyRequirement, Status, VendorAnswer


def _req(crit: str = "critical", ev: list[str] | None = None, allows_na: bool = False) -> PolicyRequirement:
    return PolicyRequirement(
        control_id="C1",
        title="T",
        domain="d",
        criticality=crit,
        allows_na=allows_na,
        expected_evidence=ev if ev is not None else ["mfa"],
    )


def test_yes_with_evidence_is_compliant():
    a = evaluate(VendorAnswer(control_id="C1", response="yes", evidence="MFA enforced"), _req())
    assert a.status == Status.COMPLIANT
    assert a.severity is None


def test_yes_without_evidence_is_partial():
    a = evaluate(VendorAnswer(control_id="C1", response="yes", evidence="we are secure"), _req())
    assert a.status == Status.PARTIAL


def test_no_is_gap_at_control_criticality():
    a = evaluate(VendorAnswer(control_id="C1", response="no"), _req(crit="critical"))
    assert a.status == Status.GAP
    assert a.severity == Criticality.CRITICAL


def test_na_allowed_is_not_applicable():
    a = evaluate(VendorAnswer(control_id="C1", response="na"), _req(allows_na=True))
    assert a.status == Status.NOT_APPLICABLE


def test_na_not_allowed_is_gap():
    a = evaluate(VendorAnswer(control_id="C1", response="na"), _req(allows_na=False))
    assert a.status == Status.GAP


def test_partial_downgrades_severity():
    a = evaluate(VendorAnswer(control_id="C1", response="partial"), _req(crit="high"))
    assert a.status == Status.PARTIAL
    assert a.severity == Criticality.MEDIUM
