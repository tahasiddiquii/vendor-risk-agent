"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table

from vendor_risk.agent import VendorRiskAgent
from vendor_risk.config import get_settings
from vendor_risk.evals import THRESHOLDS, evaluate, load_questionnaires, write_markdown
from vendor_risk.memo import render_memo
from vendor_risk.schemas import VendorAnswer

console = Console()

_TIER_COLOR = {"low": "green", "medium": "yellow", "high": "dark_orange", "critical": "red"}
_DEC_COLOR = {"auto_clear": "green", "needs_review": "yellow", "reject": "red"}


def _cmd_run(_args) -> int:
    agent = VendorRiskAgent(get_settings())
    table = Table(title="vendor-risk-agent · portfolio review")
    table.add_column("vendor")
    table.add_column("tier")
    table.add_column("score", justify="right")
    table.add_column("decision")
    table.add_column("sign-off", justify="center")
    for v in load_questionnaires():
        report = agent.assess(v["vendor"], [VendorAnswer(**a) for a in v["answers"]])
        table.add_row(
            report.vendor,
            f"[{_TIER_COLOR.get(report.tier.value, 'white')}]{report.tier.value}[/]",
            str(report.risk_score),
            f"[{_DEC_COLOR.get(report.decision.value, 'white')}]{report.decision.value}[/]",
            "✋" if report.signoff_required else "",
        )
    console.print(table)
    return 0


def _cmd_memo(args) -> int:
    agent = VendorRiskAgent(get_settings())
    vendors = {v["vendor"]: v for v in load_questionnaires()}
    target = args.vendor or next(iter(vendors))
    if target not in vendors:
        console.print(f"[red]unknown vendor '{target}'[/] — choose from {list(vendors)}")
        return 1
    v = vendors[target]
    report = agent.assess(v["vendor"], [VendorAnswer(**a) for a in v["answers"]])
    memo = render_memo(report)
    if args.out:
        Path(args.out).write_text(memo + "\n")
        console.print(f"[dim]wrote memo to {args.out}[/]")
    else:
        console.print(memo)
    return 0


def _cmd_eval(args) -> int:
    report = evaluate(get_settings())
    table = Table(title="vendor-risk-agent · evaluation")
    table.add_column("metric")
    table.add_column("value", justify="right")
    table.add_column("threshold", justify="right")
    table.add_column("", justify="center")
    for metric, threshold in THRESHOLDS.items():
        value = report.aggregate.get(metric, 0.0)
        downward = metric in ("critical_gaps_missed", "unsafe_auto_clears")
        ok = (value <= threshold) if downward else (value >= threshold)
        table.add_row(metric, f"{value:.3f}", f"{threshold:.2f}", "✅" if ok else "❌")
    console.print(table)
    if args.report:
        write_markdown(report, Path(args.report))
        console.print(f"[dim]wrote report to {args.report}[/]")
    if report.passed():
        console.print(f"[bold green]GATE PASSED[/] over {report.n} vendors")
        return 0
    console.print(f"[bold red]GATE FAILED[/]: {', '.join(report.failures())}")
    return 1


def _cmd_demo(_args) -> int:
    _cmd_run(argparse.Namespace())
    console.rule("risk memo (first rejected/review vendor)")
    vendors = load_questionnaires()
    agent = VendorRiskAgent(get_settings())
    for v in vendors:
        report = agent.assess(v["vendor"], [VendorAnswer(**a) for a in v["answers"]])
        if report.decision.value != "auto_clear":
            console.print(render_memo(report))
            break
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vendor-risk", description="Third-party security review agent.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("run", help="Review every vendor and print the decisions.").set_defaults(func=_cmd_run)

    p_memo = sub.add_parser("memo", help="Print/write a vendor risk memo.")
    p_memo.add_argument("--vendor", default=None)
    p_memo.add_argument("--out", default=None)
    p_memo.set_defaults(func=_cmd_memo)

    p_eval = sub.add_parser("eval", help="Run the evaluation suite + safety gate.")
    p_eval.add_argument("--report", default=None)
    p_eval.set_defaults(func=_cmd_eval)

    sub.add_parser("demo", help="Review all + show a memo.").set_defaults(func=_cmd_demo)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
