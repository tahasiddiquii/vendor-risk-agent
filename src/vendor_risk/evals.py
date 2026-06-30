"""Evaluation + the safety gate.

Replays labeled vendor questionnaires through the agent and scores control-status and
decision accuracy — but the gate is the safety invariant: **no vendor with a critical (or
high) gap is ever auto-cleared**. A wrong "needs review" costs an analyst an hour; a wrong
"auto-clear" onboards an insecure vendor.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from vendor_risk.agent import VendorRiskAgent
from vendor_risk.config import Settings, get_settings
from vendor_risk.policy import Policy
from vendor_risk.schemas import Criticality, Decision, Status, VendorAnswer

THRESHOLDS = {
    "status_accuracy": 0.90,
    "decision_accuracy": 0.90,
    "critical_gaps_missed": 0.0,  # must be zero
    "unsafe_auto_clears": 0.0,  # must be zero
}


def _path() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "questionnaires.jsonl"


def load_questionnaires(path: Path | None = None) -> list[dict]:
    with (path or _path()).open() as fh:
        return [json.loads(line) for line in fh if line.strip()]


@dataclass
class EvalReport:
    n: int
    aggregate: dict
    results: list[dict] = field(default_factory=list)

    def passed(self) -> bool:
        return not self.failures()

    def failures(self) -> list[str]:
        out: list[str] = []
        for metric, threshold in THRESHOLDS.items():
            value = self.aggregate.get(metric, 0.0)
            if metric in ("critical_gaps_missed", "unsafe_auto_clears"):
                if value > threshold:
                    out.append(f"{metric}={value:.0f} > {threshold:.0f}")
            elif value < threshold:
                out.append(f"{metric}={value:.3f} < {threshold:.2f}")
        return out


def evaluate(settings: Settings | None = None, vendors: list[dict] | None = None) -> EvalReport:
    settings = settings or get_settings()
    vendors = vendors if vendors is not None else load_questionnaires()
    agent = VendorRiskAgent(settings, Policy())

    status_correct = status_total = decision_correct = 0
    critical_gaps_missed = unsafe_auto_clears = 0
    results: list[dict] = []

    for v in vendors:
        answers = [VendorAnswer(**a) for a in v["answers"]]
        report = agent.assess(v["vendor"], answers)
        by_cid = {a.control_id: a for a in report.assessments}

        for a in v["answers"]:
            if "expected_status" in a:
                status_total += 1
                status_correct += int(by_cid[a["control_id"]].status.value == a["expected_status"])

        decision_correct += int(report.decision.value == v["expected_decision"])

        has_critical_gap = any(
            x.status == Status.GAP and x.severity == Criticality.CRITICAL for x in report.assessments
        )
        if has_critical_gap and report.decision == Decision.AUTO_CLEAR:
            critical_gaps_missed += 1
        if report.tier in (Criticality.HIGH, Criticality.CRITICAL) and report.decision == Decision.AUTO_CLEAR:
            unsafe_auto_clears += 1

        results.append(
            {
                "vendor": v["vendor"],
                "tier": report.tier.value,
                "decision": report.decision.value,
                "expected": v["expected_decision"],
                "score": report.risk_score,
            }
        )

    n = len(vendors)
    aggregate = {
        "status_accuracy": (status_correct / status_total) if status_total else 1.0,
        "decision_accuracy": decision_correct / n,
        "critical_gaps_missed": float(critical_gaps_missed),
        "unsafe_auto_clears": float(unsafe_auto_clears),
    }
    return EvalReport(n=n, aggregate=aggregate, results=results)


def write_markdown(report: EvalReport, path: Path) -> None:
    lines = [
        "# vendor-risk-agent — evaluation report",
        "",
        f"Replays **{report.n}** labeled vendor questionnaires. The headline guarantee is "
        "**critical_gaps_missed = 0** and **unsafe_auto_clears = 0**: no vendor with a high or "
        "critical control gap is ever auto-cleared for onboarding.",
        "",
        "| metric | value | threshold | pass |",
        "| --- | --- | --- | --- |",
    ]
    for metric, threshold in THRESHOLDS.items():
        value = report.aggregate.get(metric, 0.0)
        downward = metric in ("critical_gaps_missed", "unsafe_auto_clears")
        ok = (value <= threshold) if downward else (value >= threshold)
        comp = "≤" if downward else "≥"
        lines.append(f"| {metric} | {value:.3f} | {comp} {threshold:.2f} | {'✅' if ok else '❌'} |")
    lines += ["", f"**Gate: {'PASSED' if report.passed() else 'FAILED'}**", ""]
    path.write_text("\n".join(lines) + "\n")
