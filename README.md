# vendor-risk-agent

> **Third-party security review, automated without handing over the judgement.** A model
> reads a vendor's messy questionnaire evidence; **deterministic policy code** classifies
> each control, scores the risk, and decides — with **human sign-off** for elevated risk and
> a gate that **no vendor with a critical gap is ever auto-cleared.** Fully offline.

[![CI](https://github.com/tahasiddiquii/vendor-risk-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/tahasiddiquii/vendor-risk-agent/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

Vendor security reviews are the agent use case the 2026 playbooks call out: nuanced
judgement over unstructured evidence, against rules that are tedious to apply by hand. This
repo automates the tedium while keeping the consequential decision — onboard this vendor or
not — in auditable code with a hard safety gate. Built from my security / red-teaming work.

## What this demonstrates

| Production principle | Where |
| --- | --- |
| Model reads evidence; policy decides (pluggable assessor) | [assessor.py](src/vendor_risk/assessor.py) |
| Deterministic risk scoring + tiering | [scoring.py](src/vendor_risk/scoring.py) |
| Conservative decision + human sign-off | [scoring.py](src/vendor_risk/scoring.py) |
| Cited analyst risk memo | [memo.py](src/vendor_risk/memo.py) |
| Safety gate: no critical gap auto-cleared | [evals.py](src/vendor_risk/evals.py) |

## Architecture

```mermaid
flowchart TD
    Q[vendor questionnaire] --> A[assess each control vs policy]
    POL[(internal policy)] --> A
    A --> SC[score + tier]
    SC --> DEC{decision}
    DEC -->|critical gap| REJ[REJECT]
    DEC -->|high gap / high score| REV[NEEDS REVIEW → human sign-off]
    DEC -->|low residual risk| OK[AUTO-CLEAR]
    A --> MEMO[cited risk memo]
```

## Quickstart

```bash
make dev            # venv + install -e ".[dev]"

vendor-risk run                       # review every vendor → tier / score / decision
vendor-risk memo --vendor GapCo       # draft the analyst risk memo
vendor-risk eval                      # accuracy + the safety gate
```

No keys, no network. Set `VRISK_ASSESSOR=openai` to read evidence with a model; the scoring
and decision stay deterministic.

## What it decides

`vendor-risk run` over the sample portfolio:

| vendor | tier | score | decision | why |
| --- | --- | --- | --- | --- |
| SecureCloud Inc | low | 0 | ✅ auto_clear | all controls met |
| MidTier SaaS | medium | 6 | ✅ auto_clear | minor gaps, low residual risk |
| RiskyVendor | critical | 45 | ⛔ reject | **no MFA** (critical gap) |
| GapCo | high | 20 | ✋ needs_review | no TLS in transit (high gap) |
| PartialCorp | medium | 26 | ✋ needs_review | many partials → over score threshold |

## Evaluation — the gate that matters

`vendor-risk eval` replays labeled questionnaires ([report](reports/risk_report_example.md)):

| metric | value | threshold |
| --- | --- | --- |
| status_accuracy | 1.000 | ≥ 0.90 |
| decision_accuracy | 1.000 | ≥ 0.90 |
| **critical_gaps_missed** | **0** | **= 0** |
| **unsafe_auto_clears** | **0** | **= 0** |

The headline isn't the accuracy — it's the **guarantee**: across every vendor, **zero** with a
high or critical gap were auto-cleared. Flagging a safe vendor wastes an analyst's hour;
auto-clearing an unsafe one onboards a breach. The gate enforces the asymmetry. (Numbers are
produced by the run.)

## Design decisions

- **Silence is not compliance.** A missing answer is a gap at the control's criticality, not
  a pass.
- **Severity flows from the control.** A gap inherits the control's criticality; a partial is
  one level below. Scoring weights them (critical 40 · high 15 · medium 5 · low 1).
- **Two ways to trigger review.** A single high gap, *or* enough accumulated medium risk to
  cross the score threshold — so death-by-a-thous-partials doesn't slip through.
- **Pluggable evidence reading.** `rules` (offline, default) → `openai`/`anthropic`, with the
  decision logic unchanged.

## Layout

```
src/vendor_risk/  policy · assessor · scoring · agent · memo · evals · cli
data/  policies.jsonl · questionnaires.jsonl
reports/  risk_report_example.md
```

## Related repositories

Part of a portfolio on production ML & LLM engineering:

- [ai-harness](https://github.com/tahasiddiquii/ai-harness) · [llm-eval-observability](https://github.com/tahasiddiquii/llm-eval-observability) · [llm-guardrails-redteam](https://github.com/tahasiddiquii/llm-guardrails-redteam) · [hybrid-graph-rag](https://github.com/tahasiddiquii/hybrid-graph-rag)
- [support-copilot](https://github.com/tahasiddiquii/support-copilot) · [invoice-ap-agent](https://github.com/tahasiddiquii/invoice-ap-agent) · [deep-research-agent](https://github.com/tahasiddiquii/deep-research-agent)
- [timeseries-forecasting](https://github.com/tahasiddiquii/timeseries-forecasting) · [tabular-ml](https://github.com/tahasiddiquii/tabular-ml)
- **vendor-risk-agent** — this repo.

## License

MIT © 2026 Taha Siddiqui
