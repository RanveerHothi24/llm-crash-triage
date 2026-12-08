# Crash triage report

500 reports from 326 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_after_background | 105 | 151 |
| 2 | navmesh_stack_overflow | 54 | 81 |
| 3 | texture_cache_after_quality_drop | 48 | 79 |
| 4 | vk_swapchain_out_of_date | 32 | 43 |
| 5 | gamepad_poll_disconnect | 24 | 35 |
| 6 | purchase_complete_null_deref | 21 | 30 |
| 7 | adreno_pipeline_compile_crash | 13 | 21 |
| 8 | oom_kills | 8 | 19 |
| 9 | save_chunk_INV2 | 6 | 26 |

## 1. audio_voice_after_background

105 users (32% of affected users), 151 reports.

Audio-thread segfaults (VoiceBuffer::Read / AudioMixer::MixVoices) right after app_foreground following app_background, on both platforms and all versions. Voice buffers are likely released or invalidated on backgrounding and still read on resume. Check the audio pause/resume lifecycle and voice teardown.

Rule: `{"thread": ["audio"]}`

## 2. navmesh_stack_overflow

54 users (17% of affected users), 81 reports.

Stack overflow on the AI thread in NavMesh::ExpandNode, always after checkpoints in Harbour_02 (cp3 to cp5). The recursion is probably unbounded on that level's navmesh. Make the expansion iterative or add a depth limit, and check the Harbour_02 navmesh data.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_cache_after_quality_drop

48 users (15% of affected users), 79 reports.

Texture cache use-after-free on the streaming and main threads after memory_warning and texture_quality_reduced. It is most common on 2.4.0 and around the Canyon_03 chunk activation. Check how texture cache entries are released when the quality drops, against concurrent mip uploads and material binds.

Rule: `{"top_frame_contains": "TextureCache", "none_of": [{"exception_contains": "OOM"}]}`

## 4. vk_swapchain_out_of_date

32 users (10% of affected users), 43 reports.

Android render-thread abort: VK_ERROR_OUT_OF_DATE_KHR is not handled in Present/RecreateSwapchain after orientation change or split-screen resize. Mali devices only. Handle the error by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. gamepad_poll_disconnect

24 users (7% of affected users), 35 reports.

Input-thread null or dangling dereference in GamepadDevice::Poll straight after controller_disconnected. The device object is likely freed while the input thread still polls it. Add synchronization or a liveness check on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. purchase_complete_null_deref

21 users (6% of affected users), 30 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete when the billing result callback arrives after iap_purchase_started. Likely a stale or destroyed store screen or its state. Check the callback lifetime and null guards; the most reports are on 2.4.1.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. adreno_pipeline_compile_crash

13 users (4% of affected users), 21 reports.

Render-thread crash inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile. It only happens on Adreno driver build V@0502.0. Often seen at launch, which points to a bad pipeline cache or driver bug. Check the cache data and consider a workaround or blocklist for that driver.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. oom_kills

8 users (2% of affected users), 19 reports.

iOS memory-pressure kills on devices with 3 GB of RAM or less (iPhone XR, SE 2nd gen), after memory warnings, often around Citadel_02 loads. The stack is incidental. Reduce the memory footprint in heavy scenes and respond to memory warnings earlier.

Rule: `{"exception_contains": "OOM_KILL"}`

## 9. save_chunk_INV2

6 users (2% of affected users), 26 reports.

Assertion on unknown save chunk 'INV2' at launch after a cloud save download. Only about 6 users, who crash repeatedly on 2.4.x. Likely a newer or different save format; make the serializer skip unknown chunks and check the cloud save versioning.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 17 tool calls, 22.7s, $0.084. Stopped: finished.
