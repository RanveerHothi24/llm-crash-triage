import pytest

from crashtriage.models import CrashReport, Group, TriageResult
from crashtriage.scoring import bcubed, score


def fake_report(rid, user):
    return CrashReport(rid, user, "2026-12-01T00:00:00Z", "2.4.0", "ios", "18.5", "iPhone 12",
                       "Apple A14 GPU", 4096, "main", "SIGSEGV", "", ["GameCore  f()  (a.cpp:1)"], [])


TRUTH = {"a": "x", "b": "x", "c": "x", "d": "y"}


def test_perfect():
    assert bcubed({"a": 1, "b": 1, "c": 1, "d": 2}, TRUTH) == (1.0, 1.0, 1.0)


def test_everything_in_one_group():
    p, r, _ = bcubed({k: 1 for k in TRUTH}, TRUTH)
    assert r == 1.0
    assert p == pytest.approx((3 * 0.75 + 0.25) / 4)


def test_everything_alone():
    p, r, _ = bcubed({k: k for k in TRUTH}, TRUTH)
    assert p == 1.0
    assert r == pytest.approx((3 * (1 / 3) + 1) / 4)


def test_unassigned_and_missing_count_as_singletons():
    reports = [fake_report(k, f"u{k}") for k in TRUTH]
    result = TriageResult(groups=[Group("g", ["a", "b"])], unassigned=["c"])
    s = score(result, reports, TRUTH)
    assert s.n_missing == 1  # d was never mentioned
    assert s.precision == 1.0
    assert s.recall < 1.0


def test_groups_ranked_by_users_not_reports():
    reports = [fake_report("a", "u1"), fake_report("b", "u1"), fake_report("c", "u1"),
               fake_report("d", "u2"), fake_report("e", "u3")]
    result = TriageResult(groups=[Group("many_reports", ["a", "b", "c"]), Group("many_users", ["d", "e"])])
    result.finalise(reports)
    assert [g.name for g in result.groups] == ["many_users", "many_reports"]
    assert [g.users_affected for g in result.groups] == [2, 1]


def test_cause_outcomes_spots_splits_and_merges():
    from crashtriage.scoring import cause_outcomes
    truth = {"a1": "a", "a2": "a", "a3": "a", "a4": "a", "b1": "b", "b2": "b", "b3": "b", "c1": "c", "c2": "c"}
    result = TriageResult(groups=[Group("ab", ["a1", "a2", "a3", "a4", "b1", "b2", "b3"]),
                                  Group("c_half", ["c1"]), Group("c_other", ["c2"])])
    out = cause_outcomes(result, truth)
    assert out["a"]["merged_with"] == ["b"] and not out["a"]["split"]
    assert out["c"]["split"] and out["c"]["merged_with"] == []
