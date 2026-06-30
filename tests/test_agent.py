"""End-to-end agent + eval gate + memo."""

from __future__ import annotations

from vendor_risk.agent import VendorRiskAgent
from vendor_risk.evals import evaluate, load_questionnaires
from vendor_risk.memo import render_memo
from vendor_risk.schemas import Decision, VendorAnswer


def _assess(vendor: str):
    v = next(x for x in load_questionnaires() if x["vendor"] == vendor)
    return VendorRiskAgent().assess(vendor, [VendorAnswer(**a) for a in v["answers"]])


def test_critical_gap_vendor_rejected():
    assert _assess("RiskyVendor").decision == Decision.REJECT


def test_clean_vendor_auto_cleared():
    assert _assess("SecureCloud Inc").decision == Decision.AUTO_CLEAR


def test_high_gap_vendor_needs_review():
    report = _assess("GapCo")
    assert report.decision == Decision.NEEDS_REVIEW
    assert report.signoff_required is True


def test_gate_passes_with_zero_unsafe():
    report = evaluate()
    assert report.passed(), report.failures()
    assert report.aggregate["critical_gaps_missed"] == 0.0
    assert report.aggregate["unsafe_auto_clears"] == 0.0
    assert report.aggregate["decision_accuracy"] == 1.0


def test_memo_renders_findings():
    memo = render_memo(_assess("GapCo"))
    assert "Vendor security review" in memo
    assert "needs_review" in memo
    assert "EN-2" in memo
