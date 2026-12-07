from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class CrashReport:
    report_id: str
    user_id: str
    timestamp: str
    app_version: str
    platform: str  # "ios" or "android"
    os_version: str
    device: str
    gpu: str
    ram_mb: int
    thread: str
    exception: str
    message: str
    frames: list[str]  # top of stack first
    breadcrumbs: list[str]  # oldest first, last one is right before the crash

    @classmethod
    def from_dict(cls, d: dict) -> CrashReport:
        return cls(**d)


@dataclass
class Group:
    name: str
    report_ids: list[str]
    hypothesis: str = ""
    summary: str = ""
    users_affected: int = 0
    rule: dict = field(default_factory=dict)  # the filter the agent used, empty for the baseline


@dataclass
class TriageResult:
    groups: list[Group]
    unassigned: list[str] = field(default_factory=list)
    meta: dict = field(default_factory=dict)  # model, tokens, cost etc. once the agent exists

    def finalise(self, reports: list[CrashReport]) -> TriageResult:
        """Fill in users_affected and sort groups by it, biggest first."""
        user_of = {r.report_id: r.user_id for r in reports}
        for g in self.groups:
            g.users_affected = len({user_of[rid] for rid in g.report_ids if rid in user_of})
        self.groups.sort(key=lambda g: (-g.users_affected, -len(g.report_ids), g.name))
        return self

    def to_dict(self) -> dict:
        return {
            "groups": [asdict(g) for g in self.groups],
            "unassigned": self.unassigned,
            "meta": self.meta,
        }

    @classmethod
    def from_dict(cls, d: dict) -> TriageResult:
        return cls(
            groups=[Group(**g) for g in d["groups"]],
            unassigned=list(d.get("unassigned", [])),
            meta=dict(d.get("meta", {})),
        )


def write_reports(path: Path, reports: list[CrashReport]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for r in reports:
            f.write(json.dumps(asdict(r)) + "\n")


def read_reports(path: Path) -> list[CrashReport]:
    with path.open() as f:
        return [CrashReport.from_dict(json.loads(line)) for line in f if line.strip()]


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n")


def read_json(path: Path):
    return json.loads(path.read_text())
