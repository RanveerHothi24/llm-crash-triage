"""The tools the agent can call, and the code that runs them.

The model never sees the whole batch. It looks at counts and samples, then
defines each group as a filter rule. This code applies the rules and does
all the counting, so the numbers in the final report come from code, not
from the model.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass, field

from .baseline import GAME_MODULES, parse_frame, signature
from .models import CrashReport, Group, TriageResult

LIST_FIELDS = {"platform", "app_version", "os_version", "device", "thread"}
CONTAINS_FIELDS = {
    "gpu_contains", "exception_contains", "message_contains",
    "top_frame_contains", "frame_contains", "breadcrumb_contains", "last_breadcrumb_contains",
}
INT_FIELDS = {"min_ram_mb", "max_ram_mb"}
NESTED_FIELDS = {"all_of", "any_of", "none_of"}
FILTER_FIELDS = LIST_FIELDS | CONTAINS_FIELDS | INT_FIELDS | NESTED_FIELDS

MAX_SAMPLE = 25
HEX = re.compile(r"0x[0-9a-fA-F]+")


class ToolError(Exception):
    """Bad input from the model. Goes back as an is_error tool result so it can fix it."""


# ---------------------------------------------------------------- filters

def validate_filter(f, path: str = "filter") -> None:
    if not isinstance(f, dict):
        raise ToolError(f"{path} must be an object")
    unknown = set(f) - FILTER_FIELDS
    if unknown:
        raise ToolError(f"{path} has unknown keys {sorted(unknown)}. Allowed: {sorted(FILTER_FIELDS)}")
    for key, value in f.items():
        if key in LIST_FIELDS:
            if isinstance(value, str):
                continue  # let a single string through, it's an obvious meaning
            if not (isinstance(value, list) and all(isinstance(v, str) for v in value)):
                raise ToolError(f"{path}.{key} must be a list of strings")
        elif key in CONTAINS_FIELDS and not isinstance(value, str):
            raise ToolError(f"{path}.{key} must be a string")
        elif key in INT_FIELDS and not isinstance(value, int):
            raise ToolError(f"{path}.{key} must be an integer")
        elif key in NESTED_FIELDS:
            if not isinstance(value, list) or not value:
                raise ToolError(f"{path}.{key} must be a non-empty list of filters")
            for i, sub in enumerate(value):
                validate_filter(sub, f"{path}.{key}[{i}]")


def matches(r: CrashReport, f: dict) -> bool:
    for key, value in f.items():
        if key in LIST_FIELDS:
            wanted = [value] if isinstance(value, str) else value
            if getattr(r, key).lower() not in {v.lower() for v in wanted}:
                return False
        elif key == "min_ram_mb":
            if r.ram_mb < value:
                return False
        elif key == "max_ram_mb":
            if r.ram_mb > value:
                return False
        elif key in CONTAINS_FIELDS:
            needle = value.lower()
            if key == "gpu_contains":
                hay = [r.gpu]
            elif key == "exception_contains":
                hay = [r.exception]
            elif key == "message_contains":
                hay = [r.message]
            elif key == "top_frame_contains":
                hay = [signature(r)]
            elif key == "frame_contains":
                hay = r.frames
            elif key == "breadcrumb_contains":
                hay = r.breadcrumbs
            else:
                hay = r.breadcrumbs[-1:]
            if not any(needle in h.lower() for h in hay):
                return False
        elif key == "all_of":
            if not all(matches(r, sub) for sub in value):
                return False
        elif key == "any_of":
            if not any(matches(r, sub) for sub in value):
                return False
        elif key == "none_of":
            if any(matches(r, sub) for sub in value):
                return False
    return True


# ---------------------------------------------------------------- summaries the model sees

def short_frames(r: CrashReport, n: int = 3) -> str:
    out = []
    for frame in r.frames:
        module, symbol = parse_frame(frame)
        name = symbol.split("(")[0]
        out.append(name if module in GAME_MODULES else f"{module}!{name}")
        if len(out) == n:
            break
    return " > ".join(out)


def one_line(r: CrashReport) -> str:
    return (f"{r.report_id} | {r.platform} {r.os_version} {r.device} | {r.gpu} | {r.ram_mb}MB | app {r.app_version} | "
            f"thread {r.thread} | {r.exception} | {short_frames(r)} | last: {', '.join(r.breadcrumbs[-2:])}")


def norm_message(msg: str) -> str:
    return HEX.sub("0x…", msg)


def breadcrumb_event(b: str) -> str:
    return b.split(":")[0]


def top(counter: Counter, n: int) -> dict:
    return dict(counter.most_common(n))


def breakdown(reports: list[CrashReport]) -> dict:
    ram = Counter(f"<= {r.ram_mb}MB" if r.ram_mb <= 4096 else "> 4096MB" for r in reports)
    events = Counter(e for r in reports for e in {breadcrumb_event(b) for b in r.breadcrumbs})
    return {
        "platform": top(Counter(r.platform for r in reports), 2),
        "app_version": top(Counter(r.app_version for r in reports), 5),
        "os_version": top(Counter(f"{r.platform} {r.os_version}" for r in reports), 6),
        "device": top(Counter(r.device for r in reports), 6),
        "gpu": top(Counter(r.gpu for r in reports), 6),
        "ram": top(ram, 5),
        "thread": top(Counter(r.thread for r in reports), 6),
        "exception": top(Counter(r.exception for r in reports), 6),
        "message": top(Counter(norm_message(r.message) for r in reports), 6),
        "top_game_frame": top(Counter(signature(r) for r in reports), 10),
        "last_breadcrumb": top(Counter(r.breadcrumbs[-1] if r.breadcrumbs else "" for r in reports), 6),
        "breadcrumb_events_seen": top(events, 12),
    }


# ---------------------------------------------------------------- tool schemas

FILTER_SCHEMA = {
    "type": "object",
    "description": (
        "All keys are optional and are ANDed together. List keys match any of the values (case-insensitive). "
        "*_contains keys are case-insensitive substring matches. top_frame_contains looks at the first frame "
        "from the game's own code. all_of / any_of / none_of take a list of filters with this same shape."
    ),
    "properties": {
        "platform": {"type": "array", "items": {"type": "string"}, "description": "ios or android"},
        "app_version": {"type": "array", "items": {"type": "string"}},
        "os_version": {"type": "array", "items": {"type": "string"}},
        "device": {"type": "array", "items": {"type": "string"}},
        "thread": {"type": "array", "items": {"type": "string"}},
        "gpu_contains": {"type": "string"},
        "min_ram_mb": {"type": "integer"},
        "max_ram_mb": {"type": "integer"},
        "exception_contains": {"type": "string"},
        "message_contains": {"type": "string"},
        "top_frame_contains": {"type": "string"},
        "frame_contains": {"type": "string", "description": "any frame in the stack"},
        "breadcrumb_contains": {"type": "string", "description": "any breadcrumb"},
        "last_breadcrumb_contains": {"type": "string"},
        "all_of": {"type": "array", "items": {"type": "object"}},
        "any_of": {"type": "array", "items": {"type": "object"}},
        "none_of": {"type": "array", "items": {"type": "object"}},
    },
}

TOOLS = [
    {
        "name": "get_overview",
        "description": "Counts for the whole batch: totals and breakdowns by platform, version, device, GPU, RAM, "
                       "thread, exception, message, top game frame and breadcrumbs. Start here.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_reports",
        "description": "Find reports matching a filter. Returns how many match, how many users, a breakdown of the "
                       "matches (compare it with the overview to spot what's over-represented) and a sample.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filter": FILTER_SCHEMA,
                "sample": {"type": "integer", "description": f"how many example reports to show, max {MAX_SAMPLE}, default 8"},
            },
            "required": ["filter"],
        },
    },
    {
        "name": "get_report",
        "description": "The full report: every frame, every breadcrumb, the exact message.",
        "input_schema": {
            "type": "object",
            "properties": {"report_id": {"type": "string"}},
            "required": ["report_id"],
        },
    },
    {
        "name": "define_group",
        "description": "Create or replace a group, one per root cause. Reports go to the first group (in creation "
                       "order) whose filter they match. Returns what the group ended up owning, any overlap with "
                       "other groups, and how many reports are still unassigned.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "short snake_case name for the root cause"},
                "hypothesis": {"type": "string", "description": "one sentence: what you think the bug is"},
                "filter": FILTER_SCHEMA,
            },
            "required": ["name", "hypothesis", "filter"],
        },
    },
    {
        "name": "remove_group",
        "description": "Delete a group; its reports go back to unassigned (or to a later group that matches them).",
        "input_schema": {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
        },
    },
    {
        "name": "list_unassigned",
        "description": "Breakdown and a sample of the reports no group has claimed yet.",
        "input_schema": {
            "type": "object",
            "properties": {"sample": {"type": "integer", "description": f"max {MAX_SAMPLE}, default 10"}},
        },
    },
    {
        "name": "finish",
        "description": "Call once when the groups are final. Give a summary for every group.",
        "input_schema": {
            "type": "object",
            "properties": {
                "summaries": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "summary": {"type": "string", "description": "2 or 3 sentences: likely cause, who is "
                                                                         "affected, what to check first"},
                        },
                        "required": ["name", "summary"],
                    },
                }
            },
            "required": ["summaries"],
        },
    },
]


# ---------------------------------------------------------------- the toolbox

@dataclass
class _Rule:
    name: str
    hypothesis: str
    filter: dict
    summary: str = ""


@dataclass
class Toolbox:
    reports: list[CrashReport]
    rules: list[_Rule] = field(default_factory=list)
    finished: bool = False
    calls: Counter = field(default_factory=Counter)

    def __post_init__(self):
        self.by_id = {r.report_id: r for r in self.reports}

    # assignment ------------------------------------------------------------

    def assignment(self) -> dict[str, str]:
        owner: dict[str, str] = {}
        for rule in self.rules:
            for r in self.reports:
                if r.report_id not in owner and matches(r, rule.filter):
                    owner[r.report_id] = rule.name
        return owner

    def unassigned(self) -> list[CrashReport]:
        owner = self.assignment()
        return [r for r in self.reports if r.report_id not in owner]

    # dispatch -------------------------------------------------------------

    def call(self, name: str, args: dict) -> tuple[str, bool]:
        """Run one tool. Returns (text for the tool_result, is_error)."""
        self.calls[name] += 1
        handler = getattr(self, f"t_{name}", None)
        if handler is None:
            return f"unknown tool {name}", True
        try:
            return json.dumps(handler(**(args or {})), ensure_ascii=False), False
        except ToolError as e:
            return str(e), True
        except TypeError as e:  # wrong or missing arguments
            return f"bad arguments for {name}: {e}", True

    # tools ----------------------------------------------------------------

    def t_get_overview(self) -> dict:
        return {
            "reports": len(self.reports),
            "users": len({r.user_id for r in self.reports}),
            "time_range": [self.reports[0].timestamp, self.reports[-1].timestamp] if self.reports else [],
            "breakdown": breakdown(self.reports),
            "groups_defined": len(self.rules),
        }

    def t_search_reports(self, filter: dict, sample: int = 8) -> dict:
        validate_filter(filter)
        hits = [r for r in self.reports if matches(r, filter)]
        owner = self.assignment()
        return {
            "matches": len(hits),
            "users": len({r.user_id for r in hits}),
            "already_in_groups": dict(Counter(owner[r.report_id] for r in hits if r.report_id in owner)),
            "breakdown": breakdown(hits) if hits else {},
            "sample": [one_line(r) for r in hits[: max(0, min(sample, MAX_SAMPLE))]],
        }

    def t_get_report(self, report_id: str) -> dict:
        r = self.by_id.get(report_id)
        if r is None:
            raise ToolError(f"no report {report_id}")
        return r.__dict__

    def t_define_group(self, name: str, hypothesis: str, filter: dict) -> dict:
        validate_filter(filter)
        if not filter:
            raise ToolError("filter is empty, it would match everything")
        rule = _Rule(name, hypothesis, filter)
        existing = [i for i, x in enumerate(self.rules) if x.name == name]
        if existing:
            self.rules[existing[0]] = rule
        else:
            self.rules.append(rule)

        owner = self.assignment()
        mine = [r for r in self.reports if owner.get(r.report_id) == name]
        hits = [r for r in self.reports if matches(r, filter)]
        overlap = Counter(owner[r.report_id] for r in hits if owner.get(r.report_id) not in (None, name))
        # reports this rule would also match that a later group can no longer get
        later = {x.name for x in self.rules[self.rules.index(rule) + 1:]}
        shadowing = Counter(
            x.name for r in mine for x in self.rules if x.name in later and matches(r, x.filter)
        )
        result = {
            "group": name,
            "owns_reports": len(mine),
            "owns_users": len({r.user_id for r in mine}),
            "breakdown": breakdown(mine) if mine else {},
            "unassigned_left": len(self.reports) - len(owner),
        }
        if overlap:
            result["warning_matches_reports_owned_by_earlier_groups"] = dict(overlap)
        if shadowing:
            result["warning_also_matches_later_groups"] = dict(shadowing)
        if not mine:
            result["warning"] = "this group owns no reports"
        return result

    def t_remove_group(self, name: str) -> dict:
        before = len(self.rules)
        self.rules = [x for x in self.rules if x.name != name]
        if len(self.rules) == before:
            raise ToolError(f"no group called {name}. Groups: {[x.name for x in self.rules]}")
        return {"removed": name, "unassigned_left": len(self.unassigned())}

    def t_list_unassigned(self, sample: int = 10) -> dict:
        left = self.unassigned()
        return {
            "unassigned": len(left),
            "users": len({r.user_id for r in left}),
            "breakdown": breakdown(left) if left else {},
            "sample": [one_line(r) for r in left[: max(0, min(sample, MAX_SAMPLE))]],
        }

    def t_finish(self, summaries: list[dict]) -> dict:
        names = {x.name for x in self.rules}
        given = {s.get("name"): s.get("summary", "") for s in summaries if isinstance(s, dict)}
        unknown = set(given) - names
        if unknown:
            raise ToolError(f"no groups called {sorted(unknown)}. Groups: {sorted(names)}")
        missing = names - set(given)
        if missing:
            raise ToolError(f"missing summaries for {sorted(missing)}")
        for rule in self.rules:
            rule.summary = given[rule.name]
        self.finished = True
        return {"ok": True, "groups": len(self.rules), "unassigned": len(self.unassigned())}

    # result ----------------------------------------------------------------

    def result(self) -> TriageResult:
        owner = self.assignment()
        groups = []
        for rule in self.rules:
            ids = [r.report_id for r in self.reports if owner.get(r.report_id) == rule.name]
            groups.append(Group(name=rule.name, report_ids=ids, hypothesis=rule.hypothesis,
                                summary=rule.summary, rule=rule.filter))
        unassigned = [r.report_id for r in self.reports if r.report_id not in owner]
        return TriageResult(groups=groups, unassigned=unassigned).finalise(self.reports)
