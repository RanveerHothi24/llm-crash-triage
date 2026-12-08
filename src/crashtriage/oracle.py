"""Rules I'd write by hand knowing the answers.

Not a method, a ceiling: if these can't score near 1.0 then the filter
language is missing something, and a low agent score wouldn't be the
model's fault. Unassigned one-offs are why even these don't hit 1.0.
"""

from __future__ import annotations

from .models import CrashReport, TriageResult
from .tools import Toolbox

STANDARD = [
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

# hard mode hides thread names and assert details, so these lean on deeper frames
HARD = [
    ("save_cloud_mismatch", {"frame_contains": "SaveSerializer::ReadChunk"}),
    ("vulkan_swapchain_rotation", {"frame_contains": "VkRenderer::", "exception_contains": "SIGABRT"}),
    ("ios_oom_lowram", {"exception_contains": "OOM_KILL"}),
    ("texture_uaf_streaming", {"frame_contains": "StreamingThread::Run"}),
    ("audio_resume_uaf", {"frame_contains": "AudioMixer::Render"}),
    ("controller_disconnect_race", {"frame_contains": "InputThread::Run"}),
    ("adreno_driver_shader", {"all_of": [{"gpu_contains": "V@0502"}, {"frame_contains": "vulkan.adreno"}]}),
    ("pathfinding_stack_overflow", {"frame_contains": "NavMesh::ExpandNode"}),
    ("iap_callback_after_scene_change", {"top_frame_contains": "StoreScreen::OnPurchaseComplete"}),
    ("texture_missing_asset", {"top_frame_contains": "TextureCache::Acquire", "thread": ["main"],
                               "none_of": [{"exception_contains": "OOM_KILL"}]}),
]


def oracle_result(reports: list[CrashReport], hard: bool = False) -> TriageResult:
    box = Toolbox(reports)
    for name, f in HARD if hard else STANDARD:
        out, err = box.call("define_group", {"name": name, "hypothesis": "known answer", "filter": f})
        assert not err, out
    return box.result()
