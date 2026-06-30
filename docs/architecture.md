# Architecture

How a vendor questionnaire becomes an auditable onboarding decision.

## Flow

```mermaid
flowchart TD
    Q[vendor questionnaire] --> A[assess each control<br/>answer vs policy requirement]
    POL[(internal policy)] --> A
    A --> ASMT[Assessments<br/>compliant / partial / gap]
    ASMT --> SC[score + tier]
    SC --> DEC{decision}
    DEC -->|critical gap| REJ[REJECT]
    DEC -->|high gap or high score| REV[NEEDS REVIEW → human sign-off]
    DEC -->|low residual risk| OK[AUTO-CLEAR]
    ASMT --> MEMO[cited risk memo]
```

## The model only reads; the policy decides

Reading free-text vendor evidence is the one place a model helps — and it's pluggable
([assessor.py](src/vendor_risk/assessor.py), `VRISK_ASSESSOR=openai`). But the *severity* of
a finding, the *risk score*, and the *onboarding decision* are deterministic, typed code.
That keeps the review auditable and the safety guarantee real.

## Classification → severity

| vendor answer | result | severity |
| --- | --- | --- |
| "yes" + required evidence | compliant | — |
| "yes" but thin evidence | partial | one level below the control |
| "partial" | partial | one level below the control |
| "no" / missing / disallowed N/A | **gap** | the control's criticality |
| "N/A" where allowed | not applicable | — |

A missing answer is treated as a gap, not a pass — silence is not compliance.

## Scoring and the decision

[scoring.py](src/vendor_risk/scoring.py) weights findings (critical 40 · high 15 · medium
5 · low 1) into a risk score, takes the tier as the worst finding, and decides:

- **CRITICAL gap → reject** (don't onboard).
- **HIGH gap, or cumulative score over threshold → needs review** (a human signs off to
  accept the risk).
- **otherwise → auto-clear.**

## The safety gate

The expensive mistake in third-party risk isn't flagging a safe vendor — it's *auto-clearing
an unsafe one*. So the CI gate ([evals.py](src/vendor_risk/evals.py)) requires
**critical_gaps_missed = 0** and **unsafe_auto_clears = 0**: across every labeled
questionnaire, no vendor with a high or critical gap is ever auto-cleared. Status and
decision accuracy are reported alongside, but that invariant is the one that fails the build.
