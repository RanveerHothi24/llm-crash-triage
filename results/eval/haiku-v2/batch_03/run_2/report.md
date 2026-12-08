# Crash triage report

500 reports from 326 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voice_buffer_read_audio | 105 | 151 |
| 2 | navmesh_expand_stack_overflow | 54 | 81 |
| 3 | texture_cache_streaming | 48 | 79 |
| 4 | vk_swapchain_out_of_date | 32 | 43 |
| 5 | gamepad_poll_disconnect | 24 | 35 |
| 6 | store_purchase_callback_android | 21 | 30 |
| 7 | adreno_pipeline_compile_driver | 13 | 21 |
| 8 | oom_kill_citadel | 8 | 19 |
| 9 | save_chunk_inv2_assert | 6 | 26 |

## 1. voice_buffer_read_audio

105 users (32% of affected users), 151 reports.

Audio thread reads freed voice buffers (VoiceBuffer::Read / AudioMixer::MixVoices) with SIGSEGV or EXC_BAD_ACCESS, always right after app_background then app_foreground. Affects both iOS and Android across all app versions (151 reports, about 105 users). Check voice lifetime across backgrounding and audio focus loss, and whether voices are stopped and buffers released before the audio callback resumes.

Rule: `{"thread": ["audio"], "last_breadcrumb_contains": "app_foreground", "any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_expand_stack_overflow

54 users (17% of affected users), 81 reports.

Recursive NavMesh::ExpandNode on the AI thread hits the stack guard page (stack overflow) in Harbour_02, always after checkpoints harbour_02_cp3 to cp5. Mostly Android plus some iOS, 81 reports across about 54 users. Check the recursion depth or the explored-node limit in the pathfinder and the AI thread's stack size.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_cache_streaming

48 users (15% of affected users), 79 reports.

Texture cache acquire/release faults on the streaming thread (and sometimes main) during mip streaming, typically after memory warnings and texture_quality_reduced high->medium or medium->low, or in canyon_03 chunk activation. Affects iOS and Android (79 reports, about 48 users). Check for use of textures after release or eviction under memory pressure, and whether the quality downgrade path frees textures still referenced by in-flight uploads.

Rule: `{"top_frame_contains": "TextureCache"}`

## 4. vk_swapchain_out_of_date

32 users (10% of affected users), 43 reports.

Android render thread asserts on VK_ERROR_OUT_OF_DATE_KHR not being handled, after orientation_changed or split-screen window_resized, so the swapchain is not recreated. Affects many Mali and Galaxy devices across 2.3.2 to 2.4.1 (43 reports, 32 users). Check that present and acquire results of OUT_OF_DATE trigger a swapchain recreate, not an assert.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. gamepad_poll_disconnect

24 users (7% of affected users), 35 reports.

The input thread crashes in GamepadDevice::Poll, always right after controller_disconnected. Affects Android and iOS, mostly on 2.4.0 and 2.3.2 (35 reports, 24 users). Check that the device list is updated on disconnect and that Poll doesn't use a stale device pointer.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. store_purchase_callback_android

21 users (6% of affected users), 30 reports.

The main thread crashes in StoreScreen::OnPurchaseComplete through PurchaseManager::DispatchResult and the billing JNI callback, right after iap_purchase_started. Mostly Android with some iOS (30 reports, 21 users). Check whether the purchase result is delivered after the store screen is destroyed, and whether the callback null-checks its screen and handle.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. adreno_pipeline_compile_driver

13 users (4% of affected users), 21 reports.

The render thread crashes inside the Adreno Vulkan driver during vkCreateGraphicsPipelines via VkPipelineCache::Compile. Every case is on driver V@0502.0 across several Adreno models (21 reports, 13 users). Check the pipeline cache use, and consider a workaround or a driver-version gate for the 0502 driver.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. oom_kill_citadel

8 users (2% of affected users), 19 reports.

iOS devices with 3GB RAM or less (iPhone XR, SE 2nd gen, iPad 9th gen) are killed by the OS under memory pressure. Kills follow memory_warning events, mostly during scene_load Citadel_02. Check peak memory in Citadel_02 (particles, audio banks, textures) and whether the game responds to memory warnings early enough.

Rule: `{"message_contains": "terminated by the OS under memory pressure"}`

## 9. save_chunk_inv2_assert

6 users (2% of affected users), 26 reports.

Save loading asserts on the main thread with 'chunk INV2 not recognised' right after cloud_save_downloaded at launch, so the game aborts at the menu. Affects Android and iOS on 2.4.0 and 2.4.1 (26 reports, 6 users). Check the save format version for cloud saves written by newer builds, and add handling or a version gate for the INV2 chunk.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 26 tool calls, 27.6s, $0.009. Stopped: finished.
