"""Risk scoring + the onboarding decision.

The decision is conservative by construction: a single CRITICAL gap rejects the vendor, a
HIGH gap (or a high cumulative score) forces human sign-off, and only genuinely low-risk
vendors auto-clear. A wrong "needs review" wastes an analyst's hour; a wrong "auto-clear"
onboards an insecure vendor — so the bias is toward review.
"""

from __future__ import annotations

from vendor_risk.config import Settings
from vendor_risk.schemas import Assessment, Criticality, Decision

WEIGHTS: dict[Criticality, int] = {
    Criticality.LOW: 1,
    Criticality.MEDIUM: 5,
    Criticality.HIGH: 15,
    Criticality.CRITICAL: 40,
}


def risk_score(assessments: list[Assessment]) -> int:
    return sum(WEIGHTS[a.severity] for a in assessments if a.severity is not None)


def risk_tier(assessments: list[Assessment]) -> Criticality:
    severities = {a.severity for a in assessments if a.severity is not None}
    for level in (Criticality.CRITICAL, Criticality.HIGH, Criticality.MEDIUM):
        if level in severities:
            return level
    return Criticality.LOW


def decide(assessments: list[Assessment], score: int, settings: Settings) -> tuple[Decision, bool]:
    tier = risk_tier(assessments)
    if tier == Criticality.CRITICAL:
        return Decision.REJECT, False
    if tier == Criticality.HIGH or score >= settings.review_score_threshold:
        return Decision.NEEDS_REVIEW, True
    return Decision.AUTO_CLEAR, False
