"""The vendor-risk agent: assess -> score -> decide -> memo."""

from __future__ import annotations

from vendor_risk.assessor import assess_all
from vendor_risk.config import Settings, get_settings
from vendor_risk.policy import Policy
from vendor_risk.schemas import RiskReport, VendorAnswer
from vendor_risk.scoring import decide, risk_score, risk_tier


class VendorRiskAgent:
    def __init__(self, settings: Settings | None = None, policy: Policy | None = None) -> None:
        self.settings = settings or get_settings()
        self.policy = policy if policy is not None else Policy()

    def assess(self, vendor: str, answers: list[VendorAnswer]) -> RiskReport:
        assessments = assess_all(answers, self.policy)
        score = risk_score(assessments)
        tier = risk_tier(assessments)
        decision, signoff = decide(assessments, score, self.settings)
        return RiskReport(
            vendor=vendor,
            assessments=assessments,
            risk_score=score,
            tier=tier,
            decision=decision,
            signoff_required=signoff,
        )
