"""Turns a triage result into the Markdown report a person would read."""

from __future__ import annotations

import json

from .models import CrashReport, TriageResult


def render(result: TriageResult, reports: list[CrashReport]) -> str:
    total_users = len({r.user_id for r in reports})
    lines = [
        "# Crash triage report",
        "",
        f"{len(reports)} reports from {total_users} users, {len(result.groups)} groups, "
        f"{len(result.unassigned)} reports left unassigned.",
        "",
        "| Rank | Group | Users | Reports |",
        "| --- | --- | --- | --- |",
    ]
    for i, g in enumerate(result.groups, start=1):
        lines.append(f"| {i} | {g.name} | {g.users_affected} | {len(g.report_ids)} |")

    for i, g in enumerate(result.groups, start=1):
        share = g.users_affected / total_users if total_users else 0
        lines += [
            "",
            f"## {i}. {g.name}",
            "",
            f"{g.users_affected} users ({share:.0%} of affected users), {len(g.report_ids)} reports.",
            "",
            g.summary or g.hypothesis or "(no summary)",
        ]
        if g.rule:
            lines += ["", f"Rule: `{json.dumps(g.rule)}`"]

    meta = result.meta
    if meta.get("method") == "agent":
        u = meta["usage"]
        lines += [
            "",
            "---",
            "",
            f"Model {meta['model']}, prompt {meta['prompt']}, effort {meta['effort']}. "
            f"{meta['turns']} turns, {sum(meta['tool_calls'].values())} tool calls, {meta['seconds']}s, "
            f"${u['cost_usd']:.3f}. Stopped: {meta['stopped']}.",
        ]
    return "\n".join(lines) + "\n"
