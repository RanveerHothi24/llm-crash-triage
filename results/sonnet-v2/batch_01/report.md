# Crash triage report

500 reports from 296 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_bg_fg | 107 | 157 |
| 2 | adreno_pipeline_cache_crash | 40 | 84 |
| 3 | oom_kill_low_ram_ios | 30 | 58 |
| 4 | purchase_complete_crash | 24 | 37 |
| 5 | navmesh_stack_overflow | 22 | 31 |
| 6 | vk_out_of_date_swapchain | 19 | 27 |
| 7 | gamepad_disconnect_poll | 16 | 24 |
| 8 | texture_cache_streaming | 13 | 22 |
| 9 | save_chunk_INV2 | 10 | 45 |

## 1. audio_voice_bg_fg

107 users (36% of affected users), 157 reports.

Audio-thread segfaults in VoiceBuffer::Read / AudioMixer::MixVoices on the first audio callback after the app returns from background. Affects iOS and Android across versions. Likely voice buffers are freed or invalidated on background and still read by the mixer; check pause/resume teardown and locking.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. adreno_pipeline_cache_crash

40 users (14% of affected users), 84 reports.

Render-thread SIGSEGV inside vulkan.adreno.so (vkCreateGraphicsPipelines) called from VkPipelineCache::Compile, on Adreno devices only (driver V@0502.0). Often right after app_launch. Check the pipeline cache blob or pipeline creation parameters, and consider a driver-version workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. oom_kill_low_ram_ios

30 users (10% of affected users), 58 reports.

OS memory-pressure kills on 3GB iOS devices (iPhone XR, SE 2, iPad 9) after memory warnings, mostly around scene Citadel_02. Stacks are incidental. Reduce memory footprint in that scene and on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. purchase_complete_crash

24 users (8% of affected users), 37 reports.

Main-thread null or invalid dereference in StoreScreen::OnPurchaseComplete when the IAP result is dispatched through PurchaseManager (BillingBridge on Android, main queue on iOS). Probably the store screen is gone or state is stale when the callback arrives. Check the callback lifetime.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. navmesh_stack_overflow

22 users (7% of affected users), 31 reports.

Unbounded recursion in NavMesh::ExpandNode on the AI thread hits the stack guard page. It occurs in Harbour_02 after checkpoints cp3-cp5, on both platforms. Make the search iterative or bound its depth.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 6. vk_out_of_date_swapchain

19 users (6% of affected users), 27 reports.

VK_ERROR_OUT_OF_DATE_KHR is asserted instead of handled in Present/RecreateSwapchain on Mali Android devices. It follows an orientation change or split-screen resize. Recreate the swapchain on this result instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 7. gamepad_disconnect_poll

16 users (5% of affected users), 24 reports.

Input-thread crash in GamepadDevice::Poll right after controller_disconnected. The device object is probably freed while the input thread is still polling it. Add lifetime protection or locking around disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. texture_cache_streaming

13 users (4% of affected users), 22 reports.

Streaming-thread crashes in TextureCache::Acquire/Release after a memory warning and a texture quality reduction (high to medium to low). Likely a race between the quality-downgrade eviction and the mip streamer. Synchronise eviction with streaming.

Rule: `{"top_frame_contains": "TextureCache::"}`

## 9. save_chunk_INV2

10 users (3% of affected users), 45 reports.

Main-thread assertion at startup: SaveSerializer doesn't recognise chunk 'INV2' after a cloud save download. It affects only ~10 users, who crash repeatedly, in 2.4.x. Probably a newer or corrupt save format. Handle unknown chunks gracefully and inspect those users' saves.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 17 tool calls, 23.8s, $0.101. Stopped: finished.
