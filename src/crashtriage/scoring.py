"""Scoring a triage against the ground truth labels.

Main number is B-cubed F1. For every report it asks: of the reports in my
predicted group, how many really share my cause (precision), and of the
reports that really share my cause, how many did I end up grouped with
(recall). Averaged over reports, so big groups count more, which matches
how much they matter in practice.

Unassigned and missing reports count as groups of one, so dumping
everything in "unassigned" can't score well.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass

from .models import CrashReport, TriageResult


@dataclass
class Score:
    precision: float
    recall: float
    f1: float
    n_groups: int
    n_true_causes: int
    n_unassigned: int
    n_missing: int
    top3_match: float
    per_cause: dict[str, dict]

    def headline(self) -> str:
        return (
            f"B-cubed F1 {self.f1:.3f} (P {self.precision:.3f}, R {self.recall:.3f}) | "
            f"groups {self.n_groups} vs {self.n_true_causes} real causes | "
            f"top-3 by users {self.top3_match:.0%} | unassigned {self.n_unassigned}, missing {self.n_missing}"
        )


def predicted_clusters(result: TriageResult, all_ids: list[str]) -> tuple[dict[str, str], int]:
    """Map report id to predicted cluster id. Also returns how many ids the result forgot."""
    cluster_of: dict[str, str] = {}
    for i, g in enumerate(result.groups):
        for rid in g.report_ids:
            # if a report is put in two groups, the first one wins
            cluster_of.setdefault(rid, f"g{i}")
    for rid in result.unassigned:
        cluster_of.setdefault(rid, f"single:{rid}")
    missing = 0
    for rid in all_ids:
        if rid not in cluster_of:
            cluster_of[rid] = f"single:{rid}"
            missing += 1
    return cluster_of, missing


def bcubed(pred: dict[str, str], truth: dict[str, str]) -> tuple[float, float, float]:
    ids = list(truth)
    pred_members: dict[str, set[str]] = defaultdict(set)
    true_members: dict[str, set[str]] = defaultdict(set)
    for rid in ids:
        pred_members[pred[rid]].add(rid)
        true_members[truth[rid]].add(rid)

    p_sum = r_sum = 0.0
    for rid in ids:
        same_pred = pred_members[pred[rid]]
        same_true = true_members[truth[rid]]
        overlap = len(same_pred & same_true)
        p_sum += overlap / len(same_pred)
        r_sum += overlap / len(same_true)
    p, r = p_sum / len(ids), r_sum / len(ids)
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f1


def users_by_cause(reports: list[CrashReport], truth: dict[str, str]) -> Counter:
    users: dict[str, set[str]] = defaultdict(set)
    for r in reports:
        label = truth[r.report_id]
        if not label.startswith("misc:"):
            users[label].add(r.user_id)
    return Counter({k: len(v) for k, v in users.items()})


def top_k_match(result: TriageResult, reports: list[CrashReport], truth: dict[str, str], k: int = 3) -> float:
    """Share of the real top-k causes (by users) that show up as the majority cause of a predicted top-k group."""
    true_top = [c for c, _ in users_by_cause(reports, truth).most_common(k)]
    pred_top = []
    for g in result.groups[:k]:
        labels = Counter(truth[rid] for rid in g.report_ids if rid in truth)
        if labels:
            pred_top.append(labels.most_common(1)[0][0])
    return len(set(true_top) & set(pred_top)) / len(true_top) if true_top else 0.0


def cause_outcomes(result: TriageResult, truth: dict[str, str], min_other: int = 3) -> dict[str, dict]:
    """For each real cause: how much of it landed in one group, and which other causes share that group.
    split means under 95% in one place, merged means its group also holds min_other+ reports of another cause."""
    members: dict[str, list[str]] = {f"g{i}": g.report_ids for i, g in enumerate(result.groups)}
    pred, _ = predicted_clusters(result, list(truth))
    by_cause: dict[str, list[str]] = defaultdict(list)
    for rid, label in truth.items():
        if not label.startswith("misc:"):
            by_cause[label].append(rid)
    out = {}
    for cause, rids in by_cause.items():
        best, hits = Counter(pred[rid] for rid in rids).most_common(1)[0]
        others = Counter(truth[rid] for rid in members.get(best, []) if rid in truth)
        merged = sorted(c for c, n in others.items() if c != cause and not c.startswith("misc:") and n >= min_other)
        share = hits / len(rids)
        out[cause] = {"share": share, "split": share < 0.95, "merged_with": merged}
    return out


def score(result: TriageResult, reports: list[CrashReport], truth: dict[str, str]) -> Score:
    result.finalise(reports)
    all_ids = [r.report_id for r in reports]
    pred, missing = predicted_clusters(result, all_ids)
    pred = {rid: pred[rid] for rid in all_ids}  # ignore ids that aren't in this batch
    p, r, f1 = bcubed(pred, truth)

    # for each real cause, which predicted group took most of it and how much
    per_cause: dict[str, dict] = {}
    by_cause: dict[str, list[str]] = defaultdict(list)
    for rid, label in truth.items():
        if not label.startswith("misc:"):
            by_cause[label].append(rid)
    group_name = {f"g{i}": g.name for i, g in enumerate(result.groups)}
    for cause, rids in sorted(by_cause.items()):
        counts = Counter(pred[rid] for rid in rids)
        best, hits = counts.most_common(1)[0]
        per_cause[cause] = {
            "reports": len(rids),
            "best_group": group_name.get(best, "(unassigned)"),
            "share_in_best_group": hits / len(rids),
            "split_across": len(counts),
        }

    return Score(
        precision=p,
        recall=r,
        f1=f1,
        n_groups=len(result.groups),
        n_true_causes=len(by_cause),
        n_unassigned=len(result.unassigned),
        n_missing=missing,
        top3_match=top_k_match(result, reports, truth),
        per_cause=per_cause,
    )
