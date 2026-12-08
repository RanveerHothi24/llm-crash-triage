# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_null | 76 | 157 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | texture_streaming_low_memory | 37 | 55 |
| 4 | navmesh_recursion_overflow | 20 | 31 |
| 5 | store_purchase_callback | 19 | 27 |
| 6 | save_chunk_INV2_unrecognised | 17 | 84 |
| 7 | gamepad_disconnect_poll | 15 | 22 |
| 8 | ios_low_ram_oom_citadel | 13 | 27 |
| 9 | vk_pipeline_cache_adreno_driver | 13 | 24 |

## 1. canyon_chunk_texture_null

76 users (29% of affected users), 157 reports.

Crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6–c8. It is only in 2.4.0 and affects both platforms. Check the texture/material lifetime for those chunks. The 2.4.1 absence suggests it is already fixed.

Rule: `{"frame_contains": "LevelStreamer::ActivateChunk", "top_frame_contains": "TextureCache"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android Vulkan render thread asserts on VK_ERROR_OUT_OF_DATE_KHR in Present/RecreateSwapchain after orientation change or split-screen resize. Mostly Mali devices on 2.4.1. Handle OUT_OF_DATE/SUBOPTIMAL by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 3. texture_streaming_low_memory

37 users (14% of affected users), 55 reports.

TextureCache::Acquire/Release crashes on the streaming thread after memory_warning and texture_quality_reduced, plus some OOM kills. This is probably a race between MipStreamer uploads and texture eviction when quality is lowered. Look at synchronization between the cache and the streamer.

Rule: `{"top_frame_contains": "TextureCache"}`

## 4. navmesh_recursion_overflow

20 users (8% of affected users), 31 reports.

NavMesh::ExpandNode recurses until stack overflow on the AI thread, in Harbour_02 after checkpoints 3–5. It affects both platforms and all versions. Convert it to an iterative search or add a depth limit.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 5. store_purchase_callback

19 users (7% of affected users), 27 reports.

Null or dangling access in StoreScreen::OnPurchaseComplete when PurchaseManager dispatches the result (billing bridge on Android, main queue on iOS). It follows iap_purchase_started. Check whether the screen or callback is still alive when the result arrives.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. save_chunk_INV2_unrecognised

17 users (7% of affected users), 84 reports.

The save serializer asserts on the unknown chunk 'INV2' right after a cloud_save_downloaded at launch/main menu. It comes from only 17 users who crash repeatedly, so they are stuck in a crash loop. Make the reader skip unknown chunks and check which client version writes INV2.

Rule: `{"message_contains": "INV2"}`

## 7. gamepad_disconnect_poll

15 users (6% of affected users), 22 reports.

GamepadDevice::Poll crashes on the input thread right after controller_disconnected. The device object is probably freed while the input thread is still polling. Add locking or lifetime handling in InputRouter.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. ios_low_ram_oom_citadel

13 users (5% of affected users), 27 reports.

OOM kills on iOS devices with 3 GB or less (iPad 9th gen, iPhone XR, SE2), mostly after loading Citadel_02 and after memory warnings. Reduce the memory footprint of Citadel_02 on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 9. vk_pipeline_cache_adreno_driver

13 users (5% of affected users), 24 reports.

SIGSEGV inside vulkan.adreno.so (vkCreateGraphicsPipelines) from VkPipelineCache::Compile, often at app launch. Adreno 6xx GPUs only. Suspect a corrupt or incompatible pipeline cache blob or a driver bug. Validate or invalidate the cache and add a driver workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 6 turns, 15 tool calls, 26.5s, $0.085. Stopped: finished.
