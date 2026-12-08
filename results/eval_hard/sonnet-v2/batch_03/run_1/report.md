# Crash triage report

498 reports from 283 users, 10 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | vk_pipeline_cache_adreno | 76 | 146 |
| 2 | ios_oom_low_ram | 40 | 78 |
| 3 | texture_cache_mip_streamer | 27 | 42 |
| 4 | texture_cache_canyon_chunk | 26 | 54 |
| 5 | navmesh_stack_overflow | 20 | 34 |
| 6 | store_purchase_complete | 18 | 29 |
| 7 | gamepad_poll_disconnect | 15 | 20 |
| 8 | voicebuffer_after_background | 14 | 22 |
| 9 | swapchain_resize_assert | 12 | 18 |
| 10 | save_serializer_assert | 5 | 25 |

## 1. vk_pipeline_cache_adreno

76 users (27% of affected users), 146 reports.

SIGSEGV in Adreno Vulkan driver (vkCreateGraphicsPipelines) via VkPipelineCache::Compile; Android Adreno only, many at app launch, all versions. Check pipeline cache data validity/driver version and compile on worker threads.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 2. ios_oom_low_ram

40 users (14% of affected users), 78 reports.

OS memory-pressure kills on 3GB iPhone XR/SE2/iPad 9 (A12/A13), mostly after Citadel_02 load with memory warnings. Stack is arbitrary. Reduce memory footprint of Citadel_02 and respond to memory warnings.

Rule: `{"exception_contains": "OOM_KILL"}`

## 3. texture_cache_mip_streamer

27 users (10% of affected users), 42 reports.

Streaming-thread crash in TextureCache Acquire/Release from MipStreamer::UploadNextMip right after memory_warning and texture quality reduction. Race between quality downgrade freeing textures and mip upload; add synchronization.

Rule: `{"top_frame_contains": "TextureCache", "frame_contains": "MipStreamer"}`

## 4. texture_cache_canyon_chunk

26 users (9% of affected users), 54 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during Canyon_03 chunk activation (c6-c8), only in 2.4.0. Likely missing/invalid texture asset in those chunks; check the 2.4.0 content.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "LevelStreamer::ActivateChunk"}`

## 5. navmesh_stack_overflow

20 users (7% of affected users), 34 reports.

Stack overflow from recursive NavMesh::ExpandNode on Harbour_02 after checkpoints cp3-cp5, versions 2.4.x. Make the search iterative or bound the depth.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 6. store_purchase_complete

18 users (6% of affected users), 29 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult after iap_purchase_started. Likely the callback fires on a destroyed or changed screen; check lifetime/null guards.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. gamepad_poll_disconnect

15 users (5% of affected users), 20 reports.

Input thread crash in GamepadDevice::Poll right after controller_disconnected. Device object freed while still being polled; fix with lifetime handling or locking.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. voicebuffer_after_background

14 users (5% of affected users), 22 reports.

Audio thread crash in VoiceBuffer::Read/AudioMixer::MixVoices after app_background then app_foreground (audio interruption/route change). Voice buffers are released while the audio callback still runs; guard on resume.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 9. swapchain_resize_assert

12 users (4% of affected users), 18 reports.

Assertion abort in VkRenderer swapchain recreate/present on Android Mali devices after split-screen resize or orientation change. Handle surface size changes properly.

Rule: `{"top_frame_contains": "Assert::Fail", "none_of": [{"breadcrumb_contains": "cloud_save_downloaded"}]}`

## 10. save_serializer_assert

5 users (2% of affected users), 25 reports.

Assertion abort at launch/main menu after cloud_save_downloaded (SaveSerializer::ReadChunk), few users repeating, mostly 2.4.1. Check cloud save validation for corrupt or new-format saves.

Rule: `{"top_frame_contains": "Assert::Fail", "breadcrumb_contains": "cloud_save_downloaded"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 20 tool calls, 25.1s, $0.117. Stopped: finished.
