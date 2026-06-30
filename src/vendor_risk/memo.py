"""Render a vendor risk memo (the analyst-facing deliverable)."""

from __future__ import annotations

from vendor_risk.schemas import RiskReport, Status

_DECISION_LINE = {
    "auto_clear": "**Recommendation: auto-clear** — residual risk is low; vendor may be onboarded.",
    "needs_review": "**Recommendation: needs human sign-off** — elevated risk requires an analyst to accept.",
    "reject": "**Recommendation: reject** — a critical control gap blocks onboarding.",
}


def render_memo(report: RiskReport) -> str:
    lines = [
        f"# Vendor security review — {report.vendor}",
        "",
        f"- **Risk tier:** {report.tier.value.upper()}  ·  **score:** {report.risk_score}",
        f"- **Decision:** {report.decision.value}  ·  **human sign-off required:** {report.signoff_required}",
        "",
        _DECISION_LINE[report.decision.value],
        "",
        "## Findings",
    ]
    findings = report.findings()
    if not findings:
        lines.append("- No gaps or partial controls. Vendor meets policy.")
    for a in findings:
        sev = a.severity.value.upper() if a.severity else "-"
        lines.append(f"- [{sev}] `{a.control_id}` {a.title} — **{a.status.value}**: {a.rationale}")
    lines += ["", "## Full control coverage"]
    for a in report.assessments:
        mark = "✓" if a.status in (Status.COMPLIANT, Status.NOT_APPLICABLE) else "✗"
        lines.append(f"- {mark} `{a.control_id}` {a.title} ({a.status.value})")
    return "\n".join(lines)
