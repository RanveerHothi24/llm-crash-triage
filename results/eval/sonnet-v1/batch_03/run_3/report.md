# Crash triage report

500 reports from 326 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voicebuffer_read_after_foreground | 82 | 103 |
| 2 | navmesh_stack_overflow | 54 | 81 |
| 3 | texturecache_acquire_release | 50 | 81 |
| 4 | mixer_mixvoices | 46 | 48 |
| 5 | vk_out_of_date_unhandled | 32 | 43 |
| 6 | gamepad_poll_disconnect | 24 | 35 |
| 7 | store_purchase_complete | 21 | 30 |
| 8 | adreno_pipeline_cache_compile | 13 | 21 |
| 9 | oom_kills | 8 | 17 |
| 10 | save_inv2_chunk | 6 | 26 |

## 1. voicebuffer_read_after_foreground

82 users (25% of affected users), 103 reports.

Audio-thread crash in VoiceBuffer::Read right after app_foreground, following a background. Likely voice buffers freed or invalidated on background and read on resume. Affects both platforms and all versions; check the audio lifecycle/resume path.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. navmesh_stack_overflow

54 users (17% of affected users), 81 reports.

Stack overflow from unbounded recursion in NavMesh::ExpandNode on the AI thread. It happens around harbour_02 checkpoints cp3–cp5. Make the search iterative or add a depth limit, and check the harbour_02 navmesh.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texturecache_acquire_release

50 users (15% of affected users), 81 reports.

TextureCache Acquire/Release crashes after memory warnings and texture_quality_reduced events, and on canyon_03 chunk activation. Likely a use-after-free when the cache is evicted on quality reduction while streaming. Check locking between the streaming and main threads.

Rule: `{"top_frame_contains": "TextureCache::"}`

## 4. mixer_mixvoices

46 users (14% of affected users), 48 reports.

Audio-thread crash in AudioMixer::MixVoices right after foreground, with the same pattern as the VoiceBuffer group. Probably the same background/resume audio teardown race, so fix them together.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 5. vk_out_of_date_unhandled

32 users (10% of affected users), 43 reports.

Android-only assertion because VK_ERROR_OUT_OF_DATE_KHR isn't handled on the render thread. It follows orientation changes and split-screen resizes. Recreate the swapchain instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 6. gamepad_poll_disconnect

24 users (7% of affected users), 35 reports.

GamepadDevice::Poll dereferences an invalid address on the input thread after controller_disconnected. Likely a stale device pointer. Add a null check or lifetime handling on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 7. store_purchase_complete

21 users (6% of affected users), 30 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete after an IAP purchase starts. Probably the callback runs after the screen or its objects are destroyed. Concentrated in 2.4.1, so check recent store UI changes.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 8. adreno_pipeline_cache_compile

13 users (4% of affected users), 21 reports.

Crash inside the Adreno Vulkan driver (version V@0502.0) in vkCreateGraphicsPipelines, called from VkPipelineCache::Compile on the render thread. It affects Adreno devices with the older driver only. Check the pipeline cache data and the shader pipeline creation, and consider a driver-version workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. oom_kills

8 users (2% of affected users), 17 reports.

OS memory-pressure kills on low-RAM iOS devices (iPhone XR, SE 2, 3GB or less), often on Citadel_02 after memory warnings. Reduce the memory footprint of that scene on 3GB devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 10. save_inv2_chunk

6 users (2% of affected users), 26 reports.

Assertion at launch because the save serializer doesn't recognise the 'INV2' chunk in a cloud-downloaded save. It hits few users, repeatedly, in 2.4.x. The save was likely written by a newer or different format version, so make the loader skip unknown chunks.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 4 turns, 13 tool calls, 19.8s, $0.058. Stopped: finished.
