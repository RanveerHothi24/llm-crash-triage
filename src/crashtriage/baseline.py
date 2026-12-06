"""The non-LLM baseline: group by the first frame in our own code.

This is roughly what crash dashboards do out of the box (a "signature"),
so the agent has to beat it to be worth anything.
"""

from __future__ import annotations

from collections import defaultdict

from .models import CrashReport, Group, TriageResult

GAME_MODULES = {"GameCore", "libgamecore.so"}


def parse_frame(frame: str) -> tuple[str, str]:
    module, symbol, *_ = frame.split("  ") + [""]
    return module, symbol


def signature(report: CrashReport) -> str:
    for frame in report.frames:
        module, symbol = parse_frame(frame)
        if module in GAME_MODULES:
            return symbol.split("(")[0]
    # nothing from our code on the stack, fall back to the raw top frame
    module, symbol = parse_frame(report.frames[0])
    return f"{module}!{symbol.split(' +')[0]}"


def triage_by_top_frame(reports: list[CrashReport]) -> TriageResult:
    buckets: dict[str, list[str]] = defaultdict(list)
    for r in reports:
        buckets[signature(r)].append(r.report_id)
    groups = [Group(name=sig, report_ids=ids, hypothesis="same top game frame") for sig, ids in buckets.items()]
    return TriageResult(groups=groups, meta={"method": "baseline_top_frame"}).finalise(reports)
