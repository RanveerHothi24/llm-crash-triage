# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_texture_cache_crash | 100 | 189 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | harbour_navmesh_stack_overflow | 20 | 31 |
| 4 | store_purchase_completion_crash | 19 | 27 |
| 5 | save_chunk_inv2_assert | 17 | 84 |
| 6 | ios_oom_memory_pressure | 16 | 37 |
| 7 | gamepad_disconnect_poll_crash | 15 | 22 |
| 8 | adreno_pipeline_cache_compile | 13 | 24 |
| 9 | mip_streamer_texture_release | 12 | 13 |

## 1. canyon_texture_cache_crash

100 users (39% of affected users), 189 reports.

TextureCache::Acquire dereferences an invalid pointer on the main thread while streaming Canyon_03 chunks c6 to c8 (MaterialInstance::Bind via LevelStreamer::ActivateChunk). Most reports are on 2.4.0, and many follow texture quality reductions and memory warnings. Check texture cache lifetime and eviction during chunk activation; 189 reports, 100 users.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android render thread asserts on VK_ERROR_OUT_OF_DATE_KHR, which is not handled, so the swapchain is not recreated. It happens after orientation changes or split-screen window resizes (Galaxy A14, Pixel 8, Mali GPUs). Check VkRenderer::Present and RecreateSwapchain for the out-of-date path; 58 reports, 39 users, mostly 2.4.1.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE_KHR"}`

## 3. harbour_navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

NavMesh::ExpandNode recurses until the AI thread's stack overflows on Harbour_02 at checkpoints 3 to 5. Likely unbounded recursion in pathfinding expansion on large navmeshes. Check the recursion depth limit and convert it to an iterative search; 31 reports, 20 users, both platforms.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 4. store_purchase_completion_crash

19 users (7% of affected users), 27 reports.

StoreScreen::OnPurchaseComplete faults when the IAP result is dispatched back through PurchaseManager::DispatchResult and the billing bridge. Likely a null or stale store/screen reference when the callback arrives after the screen was closed or the scene changed. Check the lifetime of the store screen during iap_purchase_started; 27 reports, 19 users, Android and iOS.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. save_chunk_inv2_assert

17 users (7% of affected users), 84 reports.

Save deserializer asserts with "chunk 'INV2' not recognised" in SaveSerializer::ReadChunk right after cloud_save_downloaded on launch. Likely a save-format version mismatch: a cloud save written by a newer or different build is read by an older client. Check the save version header and the cloud-save compatibility path first; affects 84 reports across 17 users, spread over Android and iOS, versions 2.4.0 and 2.4.1.

Rule: `{"message_contains": "chunk 'INV2' not recognised"}`

## 6. ios_oom_memory_pressure

16 users (6% of affected users), 37 reports.

Low-RAM iOS devices (3 GB: iPad 9th gen, iPhone XR/SE) are killed by the OS under memory pressure, usually after memory_warning events during scene_load Citadel_02. Likely peak memory in Citadel_02 is too high for 3 GB devices. Check memory budget and asset loading for Citadel_02 on these devices; 37 reports, 16 users.

Rule: `{"exception_contains": "OOM_KILL"}`

## 7. gamepad_disconnect_poll_crash

15 users (6% of affected users), 22 reports.

GamepadDevice::Poll on the input thread touches a controller handle after controller_disconnected, causing a segfault. Check handle cleanup on disconnect and whether Poll still runs against the removed device; 22 reports, 15 users, mostly Android.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. adreno_pipeline_cache_compile

13 users (5% of affected users), 24 reports.

On Adreno GPUs (Android), vkCreateGraphicsPipelines segfaults inside VkPipelineCache::Compile during app_launch. Likely a corrupt or incompatible pipeline cache left on disk by an older version or driver. Check cache versioning and validation and consider clearing the cache on driver change; 24 reports, 13 users.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. mip_streamer_texture_release

12 users (5% of affected users), 13 reports.

TextureCache::Release, called from the streaming thread through MipStreamer::UploadNextMip, faults after memory_warning and texture_quality_reduced events. Likely a race between texture eviction and mip upload that frees entries still in use. Check the locking and ownership of texture entries during quality downgrades; 13 reports, 12 users, mostly iOS A16 devices.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 7 turns, 21 tool calls, 21.3s, $0.007. Stopped: finished.
