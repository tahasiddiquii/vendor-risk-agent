"""deep vendor security review — an agentic third-party risk workflow.

Assess a vendor's security questionnaire against your internal policy, classify each
control (compliant / partial / gap), score the residual risk, and draft a cited risk memo —
with human sign-off for elevated risk and a gate that no critical gap is ever auto-cleared.
Runs fully offline with a deterministic rules assessor.
"""

from __future__ import annotations

from vendor_risk.agent import VendorRiskAgent
from vendor_risk.config import Settings, get_settings
from vendor_risk.evals import THRESHOLDS, EvalReport, evaluate
from vendor_risk.policy import Policy
from vendor_risk.schemas import (
    Assessment,
    Criticality,
    Decision,
    RiskReport,
    Status,
    VendorAnswer,
)

__version__ = "0.1.0"

__all__ = [
    "THRESHOLDS",
    "Assessment",
    "Criticality",
    "Decision",
    "EvalReport",
    "Policy",
    "RiskReport",
    "Settings",
    "Status",
    "VendorAnswer",
    "VendorRiskAgent",
    "evaluate",
    "get_settings",
    "__version__",
]
