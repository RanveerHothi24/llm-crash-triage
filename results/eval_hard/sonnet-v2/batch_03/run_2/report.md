# Crash triage report

498 reports from 283 users, 10 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | adreno_vk_pipeline_compile | 76 | 146 |
| 2 | texturecache_acquire_invalid_texture | 47 | 83 |
| 3 | ios_oom_kill | 40 | 78 |
| 4 | navmesh_stack_overflow | 20 | 34 |
| 5 | purchase_complete_crash | 18 | 29 |
| 6 | gamepad_poll_disconnect | 15 | 20 |
| 7 | voicebuffer_read_background | 14 | 22 |
| 8 | swapchain_resize_assert | 12 | 18 |
| 9 | texturecache_release_race | 11 | 13 |
| 10 | save_serializer_assert | 5 | 25 |

## 1. adreno_vk_pipeline_compile

76 users (27% of affected users), 146 reports.

SIGSEGV inside Adreno vulkan driver from vkCreateGraphicsPipelines via VkPipelineCache::Compile on Android, across all versions. Often at launch; check pipeline cache data/shader compile on driver 0502.0 and add a workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 2. texturecache_acquire_invalid_texture

47 users (17% of affected users), 83 reports.

TextureCache::Acquire crashes on canyon_03 chunk activation and after texture_quality_reduced; mostly 2.4.0. Likely stale texture handle after quality downgrade or streaming race; check MaterialInstance::Bind and MipStreamer.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 3. ios_oom_kill

40 users (14% of affected users), 78 reports.

Low-RAM (3GB) iPhone XR/SE2/iPad 9 devices killed by OS under memory pressure, mostly after Citadel_02 load. Stacks are arbitrary; reduce memory footprint for that scene on A12/A13 devices.

Rule: `{"exception_contains": "OOM"}`

## 4. navmesh_stack_overflow

20 users (7% of affected users), 34 reports.

Stack overflow from recursive NavMesh::ExpandNode on Harbour_02 after checkpoints, 2.4.0/2.4.1 only. Make the expansion iterative or bound depth.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 5. purchase_complete_crash

18 users (6% of affected users), 29 reports.

StoreScreen::OnPurchaseComplete crashes on main thread when billing result is dispatched after iap_purchase_started, both platforms. Likely callback into destroyed/null screen state.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. gamepad_poll_disconnect

15 users (5% of affected users), 20 reports.

GamepadDevice::Poll on the input thread crashes right after controller_disconnected; race using freed device. Add lifetime protection on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 7. voicebuffer_read_background

14 users (5% of affected users), 22 reports.

Audio render thread crashes in VoiceBuffer::Read/AudioMixer::MixVoices after app background->foreground, sometimes with audio interruption. Voice buffers are likely freed on backgrounding while audio callback runs.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 8. swapchain_resize_assert

12 users (4% of affected users), 18 reports.

Assert in VkRenderer swapchain recreate/present after split-screen window resize or orientation change on Mali Android devices. Handle surface size changes.

Rule: `{"top_frame_contains": "Assert::Fail", "none_of": [{"breadcrumb_contains": "cloud_save_downloaded"}]}`

## 9. texturecache_release_race

11 users (4% of affected users), 13 reports.

TextureCache::Release crashes in MipStreamer right after texture quality reduction following memory warnings. Likely same lifetime bug family as Acquire; fix together.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

## 10. save_serializer_assert

5 users (2% of affected users), 25 reports.

Assertion in SaveSerializer::ReadChunk at main menu after cloud save download, from few users (repeated), mostly 2.4.1. Check cloud save validation/corrupt data handling.

Rule: `{"top_frame_contains": "Assert::Fail", "breadcrumb_contains": "cloud_save_downloaded"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 19 tool calls, 22.9s, $0.101. Stopped: finished.
