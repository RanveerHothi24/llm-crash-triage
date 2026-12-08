# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_cache_chunk_activate | 76 | 157 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | texture_cache_streaming | 29 | 45 |
| 4 | navmesh_stack_overflow | 20 | 31 |
| 5 | store_purchase_callback | 19 | 27 |
| 6 | save_inv2_chunk | 17 | 84 |
| 7 | oom_kill | 16 | 37 |
| 8 | gamepad_disconnect | 15 | 22 |
| 9 | pipeline_cache_adreno | 13 | 24 |

## 1. texture_cache_chunk_activate

76 users (29% of affected users), 157 reports.

Null or dangling texture cache entry in TextureCache::Acquire, called from MaterialInstance::Bind during LevelStreamer::ActivateChunk. It happens only on 2.4.0, in Canyon_03 chunks c6 to c8, on both platforms. Check the 2.4.0 chunk or material data for Canyon_03 and the cache lifetime. 2.4.1 looks fixed.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"], "breadcrumb_contains": "chunk_activate"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android render thread aborts on an unhandled VK_ERROR_OUT_OF_DATE_KHR in Present and RecreateSwapchain. It follows orientation changes or split-screen resizes, mostly on Mali GPUs and 2.4.1. Handle out-of-date and suboptimal results by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 3. texture_cache_streaming

29 users (11% of affected users), 45 reports.

Streaming-thread crash in TextureCache Acquire/Release (MipStreamer::UploadNextMip). It comes right after a memory warning and a texture quality reduction (high to medium or medium to low). This is likely a race between the quality downgrade, which frees textures, and the mip upload. Add synchronization or a reference count.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 4. navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

NavMesh::ExpandNode recurses until it hits the stack guard page on the AI thread. It happens in Harbour_02 after checkpoints cp3 to cp5, on all versions. Make the pathfinding iterative or bound the recursion depth.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 5. store_purchase_callback

19 users (7% of affected users), 27 reports.

Invalid memory access in StoreScreen::OnPurchaseComplete when the purchase result is dispatched to the main thread, through StoreKit or BillingBridge. It follows iap_purchase_started. Probably the callback runs after the store screen is destroyed, so check for a stale pointer.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. save_inv2_chunk

17 users (7% of affected users), 84 reports.

The save serializer asserts on an unknown 'INV2' chunk right after a cloud save download, when the main menu opens. It hits 2.4.0 and 2.4.1 on both platforms, but only 17 users, with many repeat crashes each. Check whether the new inventory chunk format is readable by the current build, and how it handles saves written by a newer or older version.

Rule: `{"message_contains": "INV2"}`

## 7. oom_kill

16 users (6% of affected users), 37 reports.

The OS kills the process under memory pressure on iOS devices with 3GB or less (iPad 9, iPhone XR, SE2, A12/A13). It mostly follows the Citadel_02 scene load, and the stack is incidental. Reduce Citadel_02 memory use and add a lower-memory texture tier for these devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 8. gamepad_disconnect

15 users (6% of affected users), 22 reports.

GamepadDevice::Poll crashes on the input thread right after controller_disconnected. The device is probably polled after it is removed. Guard the device lifetime in InputRouter.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. pipeline_cache_adreno

13 users (5% of affected users), 24 reports.

Render-thread SEGV inside the Adreno Vulkan driver, in vkCreateGraphicsPipelines called from VkPipelineCache::Compile. It happens at or shortly after launch, only on Adreno 6xx devices running driver 0502. Check the pipeline cache blob or create-info validity, and consider a workaround for that driver.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 16 tool calls, 23.0s, $0.071. Stopped: finished.
