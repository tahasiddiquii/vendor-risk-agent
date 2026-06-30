"""Typed domain model for third-party security review."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class Criticality(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


_ORDER = [Criticality.LOW, Criticality.MEDIUM, Criticality.HIGH, Criticality.CRITICAL]


def downgrade(level: Criticality) -> Criticality:
    """One severity level below (a partial control is less severe than a full gap)."""
    i = _ORDER.index(level)
    return _ORDER[max(0, i - 1)]


class Status(str, Enum):
    COMPLIANT = "compliant"
    PARTIAL = "partial"
    GAP = "gap"
    NOT_APPLICABLE = "not_applicable"


class Decision(str, Enum):
    AUTO_CLEAR = "auto_clear"  # low residual risk — onboard
    NEEDS_REVIEW = "needs_review"  # human sign-off required to accept the risk
    REJECT = "reject"  # critical gap — do not onboard


class PolicyRequirement(BaseModel):
    control_id: str
    title: str
    domain: str
    criticality: Criticality
    allows_na: bool = False
    expected_evidence: list[str] = Field(default_factory=list)


class VendorAnswer(BaseModel):
    control_id: str
    response: str  # yes | no | partial | na
    evidence: str = ""


class Assessment(BaseModel):
    control_id: str
    title: str
    domain: str
    status: Status
    severity: Criticality | None = None
    rationale: str = ""

    @property
    def is_finding(self) -> bool:
        return self.status in (Status.GAP, Status.PARTIAL)


class RiskReport(BaseModel):
    vendor: str
    assessments: list[Assessment] = Field(default_factory=list)
    risk_score: int = 0
    tier: Criticality = Criticality.LOW
    decision: Decision = Decision.AUTO_CLEAR
    signoff_required: bool = False

    def findings(self) -> list[Assessment]:
        return [a for a in self.assessments if a.is_finding]

    def gaps(self) -> list[Assessment]:
        return [a for a in self.assessments if a.status == Status.GAP]
