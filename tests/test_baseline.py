from crashtriage.baseline import signature, triage_by_top_frame
from crashtriage.generator import CAUSES, make_batch
from crashtriage.scoring import score


def test_signature_skips_system_frames():
    reports, labels = make_batch(1, 400, cause_keys=["save_cloud_mismatch"])
    assert {signature(r) for r in reports if labels[r.report_id] == "save_cloud_mismatch"} == {"Assert::Fail"}


def test_baseline_covers_every_report_once():
    reports, _ = make_batch(2, 300)
    result = triage_by_top_frame(reports)
    ids = [rid for g in result.groups for rid in g.report_ids]
    assert sorted(ids) == sorted(r.report_id for r in reports)


def test_baseline_is_beatable():
    # if the baseline were near perfect the whole project would be pointless
    reports, labels = make_batch(1, 1000, cause_keys=[c.key for c in CAUSES])
    s = score(triage_by_top_frame(reports), reports, labels)
    assert 0.3 < s.f1 < 0.9
