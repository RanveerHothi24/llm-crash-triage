# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_texture_acquire_segv | 100 | 189 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | navmesh_expand_stack_overflow | 20 | 31 |
| 4 | store_purchase_callback_crash | 19 | 27 |
| 5 | save_chunk_inv2_assert | 17 | 84 |
| 6 | ios_low_ram_memory_kill | 16 | 37 |
| 7 | gamepad_disconnect_segv | 15 | 22 |
| 8 | adreno_pipeline_compile_segv | 13 | 24 |
| 9 | mip_streamer_release_crash | 12 | 13 |

## 1. canyon_texture_acquire_segv

100 users (39% of affected users), 189 reports.

TextureCache::Acquire dereferences a bad pointer on the main thread (via MaterialInstance::Bind and LevelStreamer::ActivateChunk) while activating Canyon_03 chunks c6 to c8 (189 reports, 100 users, concentrated in app 2.4.0 on iOS and Android). Often preceded by texture_quality_reduced or memory_warning, which points to a stale texture handle after eviction. Check texture cache eviction and chunk activation ordering. It may share a root cause with mip_streamer_release_crash.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "none_of": [{"message_contains": "Process terminated"}]}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android render thread asserts on VK_ERROR_OUT_OF_DATE_KHR in VkRenderer::Present/RecreateSwapchain after orientation changes or split-screen window resizes (58 reports, 39 users, Mali-G715/G52/G78 and Galaxy A14/Pixel 8 over-represented). The swapchain is not recreated when Vulkan reports it out of date. Check the swapchain recreate path on resize/rotation and handle the error as a recreate, not an assert.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 3. navmesh_expand_stack_overflow

20 users (8% of affected users), 31 reports.

Recursive NavMesh::ExpandNode on the ai thread overflows the stack (guard page hit) during Harbour_02 at checkpoints 3 to 5 (31 reports, 20 users, mostly iOS on A13/A14 and 2.4.0). Likely unbounded or very deep recursion in the navmesh expansion on this level's graph. Check recursion depth limits, convert to an iterative search, or check the navmesh data for cycles.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 4. store_purchase_callback_crash

19 users (7% of affected users), 27 reports.

Main thread crashes in StoreScreen::OnPurchaseComplete through PurchaseManager::DispatchResult after iap_purchase_started, on both iOS and Android billing bridges (27 reports, 19 users). Likely the purchase result arrives after the store screen or scene has been torn down, so the callback uses a dead object. Check the callback lifetime and guard against a closed store or changed scene.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. save_chunk_inv2_assert

17 users (7% of affected users), 84 reports.

Save deserializer asserts 'chunk INV2 not recognised' in SaveSerializer::ReadChunk on the main thread right after cloud_save_downloaded at menu open, on both platforms (84 reports, 17 users, mostly app 2.4.0/2.4.1). Likely a cloud save written by a newer or different build containing a chunk tag this version doesn't know, or a corrupt download. Check the cloud save format/version handling and whether an unknown-chunk path should skip rather than assert.

Rule: `{"message_contains": "INV2"}`

## 6. ios_low_ram_memory_kill

16 users (6% of affected users), 37 reports.

iOS devices with 3GB RAM (iPad 9th gen, iPhone XR, iPhone SE 2nd gen) are killed by the OS under memory pressure (37 reports, 16 users). Most happen on scene_load Citadel_02 after a memory_warning, with the stack landing wherever allocation happened. Check peak memory on Citadel_02 for 3GB devices, such as texture, audio and particle budgets, and lower them or add a low-memory path.

Rule: `{"exception_contains": "OOM"}`

## 7. gamepad_disconnect_segv

15 users (6% of affected users), 22 reports.

Input thread crashes in GamepadDevice::Poll right after controller_disconnected, mostly Android (22 reports, 15 users). Likely the device handle is freed or null when a controller disconnects during polling. Check the disconnect handling and make sure Poll checks the device is still valid.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. adreno_pipeline_compile_segv

13 users (5% of affected users), 24 reports.

Adreno driver segfaults inside vkCreateGraphicsPipelines via VkPipelineCache::Compile on the render thread, typically at app_launch (24 reports, 13 users, Adreno 610/612/618/660 on Android). Likely a driver bug or a bad pipeline cache file from a previous install. Check the pipeline cache load/validation and test on these Adreno driver versions.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. mip_streamer_release_crash

12 users (5% of affected users), 13 reports.

Streaming thread crashes in TextureCache::Release via MipStreamer::UploadNextMip, after texture_quality_reduced steps following memory_warning (13 reports, 12 users, mostly 2.4.0). Likely a race between mip upload and texture release during memory-pressure downgrades. Check mip upload and release synchronization. It may share a root cause with canyon_texture_acquire_segv.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 18 tool calls, 26.4s, $0.007. Stopped: finished.
