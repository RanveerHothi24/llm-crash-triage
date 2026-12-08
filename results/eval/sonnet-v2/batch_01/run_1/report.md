# Crash triage report

500 reports from 296 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_after_foreground | 86 | 105 |
| 2 | audio_mixvoices_after_foreground | 45 | 52 |
| 3 | adreno_pipeline_cache_crash | 40 | 84 |
| 4 | oom_kill_low_ram_ios | 30 | 58 |
| 5 | purchase_complete_crash | 24 | 37 |
| 6 | navmesh_stack_overflow | 22 | 31 |
| 7 | vulkan_out_of_date_swapchain | 19 | 27 |
| 8 | gamepad_disconnect_poll | 16 | 24 |
| 9 | texture_cache_streaming_race | 13 | 22 |
| 10 | save_chunk_INV2 | 10 | 45 |

## 1. audio_voice_after_foreground

86 users (29% of affected users), 105 reports.

Audio-thread crash in VoiceBuffer::Read on both platforms immediately after app_background then app_foreground. Voice buffers are probably freed or reset on backgrounding while the mixer still reads them. Check the lifecycle and locking between the pause/resume handlers and the audio callback.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. audio_mixvoices_after_foreground

45 users (15% of affected users), 52 reports.

Audio-thread crash in AudioMixer::MixVoices after a background/foreground cycle, often with audio route changes or interruptions. This is likely the same lifecycle race as the VoiceBuffer group, but with the fault surfacing in the mixer. Fix them together.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 3. adreno_pipeline_cache_crash

40 users (14% of affected users), 84 reports.

SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile on the render thread, Android Adreno GPUs only, often at launch. Suspect a corrupt or incompatible pipeline cache blob or a driver bug; check cache validation and versioning, and consider a driver-specific workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. oom_kill_low_ram_ios

30 users (10% of affected users), 58 reports.

OS memory-pressure kills on iOS devices with 3GB RAM or less (iPhone XR, SE 2, iPad 9). They follow memory warnings and a Citadel_02 scene load, and the top frames are arbitrary. Reduce the Citadel_02 memory footprint or add a lower-memory quality tier for these devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 5. purchase_complete_crash

24 users (8% of affected users), 37 reports.

Main-thread null or invalid dereference in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult, after iap_purchase_started, on both platforms. Likely the store screen or its state is gone when the billing callback arrives. Check the callback lifetime and null guards.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. navmesh_stack_overflow

22 users (7% of affected users), 31 reports.

Stack overflow from unbounded recursion in NavMesh::ExpandNode on the AI thread, after Harbour_02 checkpoints cp3-cp5, on both platforms. Make the search iterative or add a depth limit, and check the Harbour_02 navmesh data for cycles.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 7. vulkan_out_of_date_swapchain

19 users (6% of affected users), 27 reports.

VK_ERROR_OUT_OF_DATE_KHR is asserted rather than handled in Present/RecreateSwapchain on Android Mali devices after orientation change or split-screen resize. Handle it by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 8. gamepad_disconnect_poll

16 users (5% of affected users), 24 reports.

Input-thread crash in GamepadDevice::Poll right after controller_disconnected. The device object is probably freed while the input thread still polls it. Add a lifetime or locking guard for disconnect handling.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. texture_cache_streaming_race

13 users (4% of affected users), 22 reports.

Streaming-thread crashes in TextureCache::Acquire/Release after memory_warning and texture_quality_reduced. This is a race between the quality-reduction eviction and mip streaming. Check the synchronisation of cache eviction.

Rule: `{"top_frame_contains": "TextureCache::"}`

## 10. save_chunk_INV2

10 users (3% of affected users), 45 reports.

Assertion on unrecognised 'INV2' chunk in SaveSerializer::ReadChunk right after cloud_save_downloaded at main menu, on 2.4.0/2.4.1 only. Likely a new save format (inventory v2) read by a parser that doesn't handle it, or a bad migration. Check the serializer chunk table and cloud saves written by newer builds; the same few users crash repeatedly.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 18 tool calls, 20.9s, $0.105. Stopped: finished.
