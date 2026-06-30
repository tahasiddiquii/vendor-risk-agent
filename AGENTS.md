# Agent / contributor guide

Orientation for an AI agent or new contributor working in this repo.

## What this is

An agentic **third-party security review** workflow. A vendor's security questionnaire is
assessed against an internal policy; each control is classified (compliant / partial /
gap), the residual risk is scored, and a cited memo is drafted — with human sign-off for
elevated risk. **Fully offline** with a deterministic rules assessor.

## Layout

```
src/vendor_risk/
  policy.py       load the internal control requirements
  assessor.py     evaluate each vendor answer vs the requirement -> Assessment
  scoring.py      risk score + tier + the onboarding decision
  agent.py        VendorRiskAgent: assess -> score -> decide
  memo.py         render the analyst-facing risk memo
  evals.py        labeled-questionnaire eval + safety gate (THRESHOLDS)
  cli.py          run / memo / eval / demo
data/             policies.jsonl · questionnaires.jsonl
tests/            one file per module
reports/          risk_report_example.md (committed proof)
```

## Conventions

- Python 3.11+ (CI pins 3.12). `from __future__ import annotations` everywhere. Ruff for
  lint/format (`make fmt`, `make lint`); line length 110.
- **The model only reads evidence; the policy decides.** Assessment severity, scoring, and
  the onboarding decision are deterministic, typed code. Don't move that into a prompt.
- **Conservative by construction.** A critical gap rejects; a high gap (or high cumulative
  score) needs human sign-off; only low-risk vendors auto-clear. A missing answer is a gap,
  not a pass.
- **Never hand-write metrics.** Every number comes from `evaluate()`. Change behavior,
  regenerate (`make report`), update the README.

## Definition of done

```bash
make lint   # ruff clean
make test   # all tests pass
make eval   # safety gate exits 0 (critical_gaps_missed == 0, unsafe_auto_clears == 0)
```

The same checks run in CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)).

## Extending

- New control: add it to `data/policies.jsonl` with a criticality and expected evidence.
- Real evidence reading: set `VRISK_ASSESSOR=openai`; keep `scoring.py` deterministic.
- New decision rule / weight: edit `scoring.py` and add a test.
