# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_cache_canyon_streaming | 100 | 189 |
| 2 | swapchain_out_of_date | 39 | 58 |
| 3 | navmesh_expand_stack_overflow | 20 | 31 |
| 4 | store_purchase_callback | 19 | 27 |
| 5 | save_chunk_inv2 | 17 | 84 |
| 6 | oom_memory_pressure | 16 | 37 |
| 7 | gamepad_disconnect_poll | 15 | 22 |
| 8 | vk_pipeline_compile_adreno | 13 | 24 |
| 9 | mip_streamer_texture_release | 12 | 13 |

## 1. texture_cache_canyon_streaming

100 users (39% of affected users), 189 reports.

TextureCache::Acquire dereferences a bad pointer while activating Canyon_03 chunks c6 to c8 (SIGSEGV or EXC_BAD_ACCESS). It is most common on 2.4.0 and often follows texture quality being reduced. Affects 189 reports across 100 users on both platforms. Check texture cache eviction and lifetime during chunk activation, and the Canyon_03 texture budget.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 2. swapchain_out_of_date

39 users (15% of affected users), 58 reports.

On Android, the Vulkan render thread asserts on VK_ERROR_OUT_OF_DATE_KHR and does not recreate the swapchain. It fires after orientation changes or split-screen window resizes. Affects 58 reports across 39 users, mostly on 2.4.1 and on Mali GPUs. Check the swapchain recreate path in VkRenderer::Present and RecreateSwapchain for these events.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 3. navmesh_expand_stack_overflow

20 users (8% of affected users), 31 reports.

NavMesh::ExpandNode recurses without bound on the AI thread, which causes a stack overflow (guard page hit) or an access fault. It happens in Harbour_02 at checkpoints 3 to 5. Affects 31 reports across 20 users. Check the recursion in NavMesh::ExpandNode for a missing visited-set or depth limit, especially on large harbour navmeshes.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 4. store_purchase_callback

19 users (7% of affected users), 27 reports.

StoreScreen::OnPurchaseComplete dereferences a bad pointer when the billing result is dispatched through PurchaseManager::DispatchResult and the Android BillingBridge. It happens right after iap_purchase_started. Affects 27 reports across 19 users. Check that the store screen and purchase object stay alive until the purchase callback runs, including when the screen was dismissed first.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. save_chunk_inv2

17 users (7% of affected users), 84 reports.

Save deserializer asserts with "chunk 'INV2' not recognised" when it reads a cloud-downloaded save, so the crash happens on the main thread right after launch and cloud save download, at the menu. Affects 84 reports across 17 users on app 2.4.0 and 2.4.1, on both iOS and Android. Check the save format/version written by 2.4.x against what the reader expects, and whether a server-side save version changed.

Rule: `{"message_contains": "INV2"}`

## 6. oom_memory_pressure

16 users (6% of affected users), 37 reports.

iOS devices with about 3 GB RAM (iPad 9th gen, iPhone XR, iPhone SE 2nd gen) are killed by the OS under memory pressure. Most often this happens while loading Citadel_02 after one or more memory_warning events. Affects 37 reports across 16 users. Check peak memory on Citadel_02 for low-RAM devices and whether memory warnings trigger any unloading.

Rule: `{"message_contains": "memory pressure"}`

## 7. gamepad_disconnect_poll

15 users (6% of affected users), 22 reports.

GamepadDevice::Poll on the input thread faults after a controller disconnects, usually on Android devices with a connected gamepad. Affects 22 reports across 15 users. Check that the controller handle is cleared or the poll loop is guarded when controller_disconnected fires.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. vk_pipeline_compile_adreno

13 users (5% of affected users), 24 reports.

The Adreno Vulkan driver segfaults inside vkCreateGraphicsPipelines when VkPipelineCache::Compile runs on the render thread. It almost always happens right after app_launch. Affects 24 reports across 13 users on Android Adreno 61x/66x GPUs with driver 0502. Check the pipeline cache load path and whether a stale or incompatible cache is being reused, and test on this driver version.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. mip_streamer_texture_release

12 users (5% of affected users), 13 reports.

On the streaming thread, MipStreamer::UploadNextMip uses a texture that TextureCache::Release has already freed. It happens after memory_warning and texture_quality_reduced events. Affects 13 reports across 12 users. Check the synchronization between texture release and mip upload when quality is lowered under memory pressure.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 7 turns, 21 tool calls, 21.9s, $0.007. Stopped: finished.
