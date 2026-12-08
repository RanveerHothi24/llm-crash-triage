from crashtriage.generator import CAUSES, make_batch


def test_hard_hides_thread_names_and_assert_details():
    reports, _ = make_batch(5, 600, cause_keys=[c.key for c in CAUSES], hard=True)
    threads = {r.thread for r in reports}
    assert threads - {"main"} and all(t == "main" or t.startswith("Thread-") for t in threads)
    asserts = {r.message for r in reports if r.message.startswith("Assertion")}
    assert asserts == {"Assertion failed"}


def test_hard_keeps_the_last_breadcrumb():
    plain, _ = make_batch(5, 300)
    hard, _ = make_batch(5, 300, hard=True)
    # different rng path, so compare by cause pattern instead of report by report
    audio_last = {r.breadcrumbs[-1] for r in hard if r.frames and "AudioMixer::Render" in " ".join(r.frames)}
    assert audio_last <= {"app_foreground"}
    assert plain != hard


def test_hard_adds_decoy_breadcrumbs():
    reports, labels = make_batch(5, 800, cause_keys=[c.key for c in CAUSES], hard=True)
    # memory warnings now show up well outside the two bugs that really involve memory
    others = [r for r in reports if labels[r.report_id] not in ("ios_oom_lowram", "texture_uaf_streaming")]
    share = sum("memory_warning" in r.breadcrumbs for r in others) / len(others)
    assert share > 0.2
