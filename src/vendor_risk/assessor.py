"""Control assessor — evaluate each vendor answer against the policy requirement.

Deterministic by default: a control is COMPLIANT only if the vendor answers "yes" *and*
the evidence mentions what the requirement demands; a "yes" with thin evidence is PARTIAL;
a "no", a missing answer, or a disallowed N/A is a GAP. (Set ``VRISK_ASSESSOR=openai`` to
have a model read free-text evidence; the scoring stays deterministic.)
"""

from __future__ import annotations

from vendor_risk.policy import Policy
from vendor_risk.schemas import (
    Assessment,
    PolicyRequirement,
    Status,
    VendorAnswer,
    downgrade,
)


def _has_evidence(evidence: str, expected: list[str]) -> bool:
    ev = evidence.lower()
    if not expected:
        return bool(ev.strip())
    return all(kw.lower() in ev for kw in expected)


def evaluate(answer: VendorAnswer, req: PolicyRequirement) -> Assessment:
    resp = (answer.response or "").strip().lower()
    has_ev = _has_evidence(answer.evidence, req.expected_evidence)

    if resp == "na":
        status = Status.NOT_APPLICABLE if req.allows_na else Status.GAP
    elif resp == "yes":
        status = Status.COMPLIANT if has_ev else Status.PARTIAL
    elif resp == "partial":
        status = Status.PARTIAL
    else:  # "no" or anything unrecognized / missing
        status = Status.GAP

    severity = None
    if status == Status.GAP:
        severity = req.criticality
    elif status == Status.PARTIAL:
        severity = downgrade(req.criticality)

    rationale = {
        Status.COMPLIANT: "answered yes with sufficient evidence",
        Status.PARTIAL: "claimed but evidence is incomplete",
        Status.GAP: "control not implemented (no/insufficient response)",
        Status.NOT_APPLICABLE: "not applicable per policy",
    }[status]
    return Assessment(
        control_id=req.control_id,
        title=req.title,
        domain=req.domain,
        status=status,
        severity=severity,
        rationale=rationale,
    )


def assess_all(answers: list[VendorAnswer], policy: Policy) -> list[Assessment]:
    """Assess every policy requirement; a missing answer is treated as a gap."""
    by_cid = {a.control_id: a for a in answers}
    out: list[Assessment] = []
    for req in policy.requirements:
        answer = by_cid.get(req.control_id) or VendorAnswer(control_id=req.control_id, response="no")
        out.append(evaluate(answer, req))
    return out
