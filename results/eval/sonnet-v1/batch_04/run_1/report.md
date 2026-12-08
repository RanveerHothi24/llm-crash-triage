# Crash triage report

500 reports from 259 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_acquire_chunk_activate | 76 | 157 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | texture_acquire_mip_streaming | 24 | 32 |
| 4 | navmesh_stack_overflow | 20 | 31 |
| 5 | store_purchase_callback | 19 | 27 |
| 6 | save_chunk_INV2 | 17 | 84 |
| 7 | oom_kills_low_memory | 16 | 37 |
| 8 | gamepad_disconnect_poll | 15 | 22 |
| 9 | vk_pipeline_cache_driver_crash | 13 | 24 |
| 10 | mip_streamer_release_race | 12 | 13 |

## 1. texture_acquire_chunk_activate

76 users (29% of affected users), 157 reports.

2.4.0-only SEGV/BAD_ACCESS in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk on Canyon_03 chunks c6–c8. Hits all devices and platforms. Check texture lifetime or binding for those chunks' materials in the 2.4.0 changes.

Rule: `{"frame_contains": "LevelStreamer::ActivateChunk", "top_frame_contains": "TextureCache::Acquire"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android-only render-thread abort because VK_ERROR_OUT_OF_DATE_KHR isn't handled in VkRenderer::Present/RecreateSwapchain. It follows orientation changes and split-screen resizes, mostly on Mali devices. Treat the result as a trigger to recreate the swapchain instead of asserting.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 3. texture_acquire_mip_streaming

24 users (9% of affected users), 32 reports.

Streaming-thread crashes in TextureCache::Acquire from MipStreamer::UploadNextMip right after a memory_warning and texture_quality_reduced. Likely a race between quality downgrade and eviction and mip upload. Affects all versions.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "thread": ["streaming"]}`

## 4. navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

Stack overflow on the AI thread in NavMesh::ExpandNode, seen after checkpoints on Harbour_02. Likely unbounded recursion on a large mesh. Make the search iterative or bound its depth.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 5. store_purchase_callback

19 users (7% of affected users), 27 reports.

Null or dangling access in StoreScreen::OnPurchaseComplete when PurchaseManager dispatches a purchase result (iOS dispatch and Android BillingBridge). Check that the screen is still alive when the callback arrives.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. save_chunk_INV2

17 users (7% of affected users), 84 reports.

Assertion on unknown 'INV2' save chunk after cloud_save_downloaded at launch/main menu. Only 17 users but many repeat crashes, so each is stuck in a crash loop. The save format was probably changed or a newer client wrote it. Make the reader tolerant of unknown chunks and check the cloud save versioning.

Rule: `{"message_contains": "INV2"}`

## 7. oom_kills_low_memory

16 users (6% of affected users), 37 reports.

iOS OOM kills on 3GB devices (iPad 9th gen, iPhone XR, SE2), mostly after loading the Citadel_02 scene and following memory warnings. Reduce the memory footprint of that scene and the texture budget on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 8. gamepad_disconnect_poll

15 users (6% of affected users), 22 reports.

The input thread crashes in GamepadDevice::Poll right after controller_disconnected. The device object is used after it is removed. Add lifetime or locking around device removal.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. vk_pipeline_cache_driver_crash

13 users (5% of affected users), 24 reports.

Crash inside the Adreno Vulkan driver in vkCreateGraphicsPipelines, called from VkPipelineCache::Compile on the render thread, often at app launch. Adreno 6xx Android devices only. Suspect a stale or corrupt pipeline cache blob, or a driver bug; check cache validation.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 10. mip_streamer_release_race

12 users (5% of affected users), 13 reports.

Same MipStreamer/quality-reduction race as the Acquire group, but the crash is in TextureCache::Release. Fix together with texture_acquire_mip_streaming.

Rule: `{"frame_contains": "MipStreamer::UploadNextMip"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 5 turns, 16 tool calls, 25.2s, $0.096. Stopped: finished.
