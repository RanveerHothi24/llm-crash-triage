from collections import defaultdict

import pytest

from crashtriage.generator import CAUSES, make_batch


def by_cause(reports, labels):
    out = defaultdict(list)
    for r in reports:
        out[labels[r.report_id]].append(r)
    return out


def test_same_seed_same_batch():
    a, la = make_batch(7, 200)
    b, lb = make_batch(7, 200)
    assert a == b and la == lb


def test_different_seed_different_batch():
    a, _ = make_batch(7, 200)
    b, _ = make_batch(8, 200)
    assert a != b


def test_every_report_labelled_and_ids_unique():
    reports, labels = make_batch(3, 300)
    ids = [r.report_id for r in reports]
    assert len(ids) == len(set(ids)) == len(labels)
    assert set(ids) == set(labels)


def test_misc_labels_follow_top_frame():
    reports, labels = make_batch(3, 500, misc_share=0.05)
    misc = [r for r in reports if labels[r.report_id].startswith("misc:")]
    assert misc
    for r in misc:
        assert labels[r.report_id] == "misc:" + r.frames[0].split("  ")[1]


def test_reports_are_in_time_order():
    reports, _ = make_batch(5, 300)
    times = [r.timestamp for r in reports]
    assert times == sorted(times)


@pytest.fixture(scope="module")
def all_causes():
    reports, labels = make_batch(1, 2000, cause_keys=[c.key for c in CAUSES])
    return by_cause(reports, labels)


def test_every_cause_appears(all_causes):
    for c in CAUSES:
        assert len(all_causes[c.key]) >= 5, c.key


def test_cause_constraints_hold(all_causes):
    assert all(r.app_version == "2.4.0" for r in all_causes["texture_missing_asset"])
    assert all("V@0502" in r.gpu for r in all_causes["adreno_driver_shader"])
    assert all(r.platform == "ios" and r.ram_mb <= 3072 for r in all_causes["ios_oom_lowram"])
    assert all(r.platform == "android" and "Mali" in r.gpu for r in all_causes["vulkan_swapchain_rotation"])
    assert all(r.app_version != "2.3.2" for r in all_causes["save_cloud_mismatch"])


def test_save_bug_hits_users_repeatedly(all_causes):
    reports = all_causes["save_cloud_mismatch"]
    assert len({r.user_id for r in reports}) < len(reports) / 2


def test_texture_bugs_share_a_top_frame(all_causes):
    # the trap for signature grouping
    a = {r.frames[0].split("  ")[1] for r in all_causes["texture_missing_asset"]}
    b = {r.frames[0].split("  ")[1] for r in all_causes["texture_uaf_streaming"]}
    assert a & b
