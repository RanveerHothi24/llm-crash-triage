import json

import pytest

from crashtriage.generator import CAUSES, make_batch
from crashtriage.scoring import score
from crashtriage.tools import TOOLS, Toolbox, ToolError, matches, validate_filter

# the rules I'd write by hand knowing the answers. If these can't score
# near 1.0 the filter language is missing something the model would need
ORACLE = [
    ("save_cloud_mismatch", {"message_contains": "INV2"}),
    ("vulkan_swapchain_rotation", {"message_contains": "VK_ERROR_OUT_OF_DATE"}),
    ("ios_oom_lowram", {"exception_contains": "OOM_KILL"}),
    ("texture_uaf_streaming", {"thread": ["streaming"]}),
    ("audio_resume_uaf", {"thread": ["audio"]}),
    ("controller_disconnect_race", {"thread": ["input"]}),
    ("adreno_driver_shader", {"all_of": [{"gpu_contains": "V@0502"}, {"frame_contains": "vulkan.adreno"}]}),
    ("pathfinding_stack_overflow", {"frame_contains": "NavMesh::ExpandNode"}),
    ("iap_callback_after_scene_change", {"top_frame_contains": "StoreScreen::OnPurchaseComplete"}),
    ("texture_missing_asset", {"top_frame_contains": "TextureCache::Acquire", "breadcrumb_contains": "Canyon_03"}),
]


@pytest.fixture(scope="module")
def batch():
    return make_batch(1, 1000, cause_keys=[c.key for c in CAUSES])


def call(box, tool_name, /, **args):
    out, err = box.call(tool_name, args)
    assert not err, out
    return json.loads(out)


def test_oracle_rules_score_near_perfect(batch):
    reports, labels = batch
    box = Toolbox(reports)
    for name, f in ORACLE:
        call(box, "define_group", name=name, hypothesis="known", filter=f)
    s = score(box.result(), reports, labels)
    assert s.f1 > 0.97, s.headline()
    assert s.top3_match == 1.0


def test_every_tool_has_a_handler():
    for t in TOOLS:
        assert hasattr(Toolbox, f"t_{t['name']}"), t["name"]


def test_bad_filters_are_rejected_with_a_useful_message():
    with pytest.raises(ToolError, match="unknown keys"):
        validate_filter({"stack": "x"})
    with pytest.raises(ToolError, match="list of strings"):
        validate_filter({"thread": [1, 2]})
    with pytest.raises(ToolError, match=r"any_of\[0\]"):
        validate_filter({"any_of": [{"nope": 1}]})


def test_bad_input_comes_back_as_tool_error_not_exception(batch):
    box = Toolbox(batch[0])
    out, err = box.call("define_group", {"name": "x", "hypothesis": "y", "filter": {"colour": "red"}})
    assert err and "unknown keys" in out
    out, err = box.call("get_report", {"report_id": "CR-99999"})
    assert err
    out, err = box.call("define_group", {"name": "x"})
    assert err and "bad arguments" in out
    out, err = box.call("delete_everything", {})
    assert err


def test_matching_is_case_insensitive_and_nested(batch):
    r = batch[0][0]
    assert matches(r, {"platform": [r.platform.upper()]})
    assert matches(r, {"any_of": [{"platform": ["nope"]}, {"thread": [r.thread]}]})
    assert not matches(r, {"none_of": [{"thread": [r.thread]}]})


def test_first_group_wins_and_overlap_is_reported(batch):
    box = Toolbox(batch[0])
    call(box, "define_group", name="all_ios", hypothesis="h", filter={"platform": ["ios"]})
    res = call(box, "define_group", name="main_thread", hypothesis="h", filter={"thread": ["main"]})
    assert "warning_matches_reports_owned_by_earlier_groups" in res
    owner = box.assignment()
    assert all(owner[r.report_id] == "all_ios" for r in batch[0] if r.platform == "ios")


def test_redefining_a_group_replaces_it(batch):
    box = Toolbox(batch[0])
    call(box, "define_group", name="g", hypothesis="h", filter={"thread": ["audio"]})
    call(box, "define_group", name="g", hypothesis="h2", filter={"thread": ["input"]})
    assert len(box.rules) == 1
    assert all(batch[0][i].thread == "input" for i, r in enumerate(batch[0]) if box.assignment().get(r.report_id))


def test_finish_needs_a_summary_for_every_group(batch):
    box = Toolbox(batch[0])
    call(box, "define_group", name="a", hypothesis="h", filter={"thread": ["audio"]})
    call(box, "define_group", name="b", hypothesis="h", filter={"thread": ["input"]})
    out, err = box.call("finish", {"summaries": [{"name": "a", "summary": "s"}]})
    assert err and "missing" in out and not box.finished
    out, err = box.call("finish", {"summaries": [{"name": "a", "summary": "s"}, {"name": "b", "summary": "t"}]})
    assert not err and box.finished
    assert {g.name: g.summary for g in box.result().groups} == {"a": "s", "b": "t"}


def test_tool_results_stay_small(batch):
    # these get re-sent every turn, so they need to stay compact
    box = Toolbox(batch[0])
    assert len(box.call("get_overview", {})[0]) < 6000
    assert len(box.call("search_reports", {"filter": {"platform": ["ios"]}, "sample": 100})[0]) < 12000
