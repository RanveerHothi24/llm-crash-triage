# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_cache_canyon_segv | 100 | 189 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | navmesh_stack_overflow | 20 | 31 |
| 4 | store_purchase_completion_crash | 19 | 27 |
| 5 | save_chunk_inv2_assert | 17 | 84 |
| 6 | oom_low_ram_ios | 16 | 37 |
| 7 | gamepad_disconnect_poll | 15 | 22 |
| 8 | vk_pipeline_cache_compile | 13 | 24 |
| 9 | texture_release_mip_stream | 12 | 13 |

## 1. texture_cache_canyon_segv

100 users (39% of affected users), 189 reports.

TextureCache::Acquire segfaults (SIGSEGV/EXC_BAD_ACCESS) via MaterialInstance::Bind while LevelStreamer activates Canyon_03 chunks c6 to c8, mostly on 2.4.0 across iOS and Android and across RAM sizes. Likely a texture evicted or freed while a streaming chunk still references it. Check texture lifetime and eviction during chunk activation in Canyon_03, and compare with the 2.4.0 changes.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android render thread aborts on VK_ERROR_OUT_OF_DATE_KHR not being handled, following orientation changes or split-screen window resizes. Affects mostly Galaxy A14, Pixel 8 and Mali GPUs, mostly 2.4.1. Check that swapchain recreation handles out-of-date results during Present and RecreateSwapchain after resize or rotation.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 3. navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

AI thread overflows its stack in recursive NavMesh::ExpandNode after checkpoints on Harbour_02 (cp3 to cp5), on both platforms across versions. Likely unbounded or very deep recursion on the harbour navigation graph. Check the recursion depth limit or convert ExpandNode to an iterative, bounded search.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 4. store_purchase_completion_crash

19 users (7% of affected users), 27 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult after an IAP is started, on both platforms. Likely the purchase result callback touches a store screen or object that has been destroyed or is null when the screen was left before the billing result arrived. Check the lifetime of StoreScreen when the callback fires and guard it.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. save_chunk_inv2_assert

17 users (7% of affected users), 84 reports.

Save deserializer asserts with "chunk 'INV2' not recognised" on the main thread right after cloud_save_downloaded at menu open, on both platforms and versions 2.4.0 and 2.4.1. Likely the cloud save contains a newer or different chunk format than this build understands, so it aborts instead of skipping or migrating. Check the save format version written by other builds and make unknown chunks non-fatal.

Rule: `{"message_contains": "INV2"}`

## 6. oom_low_ram_ios

16 users (6% of affected users), 37 reports.

iOS devices with 3GB RAM (iPad 9th gen, iPhone XR, iPhone SE 2nd gen) are killed by the OS under memory pressure, usually after memory_warning during a Citadel_02 scene load. The stack is wherever the allocation happened, so it says little. Check peak memory on Citadel_02 and reduce the footprint or the streamed asset budget for 3GB devices.

Rule: `{"exception_contains": "OOM"}`

## 7. gamepad_disconnect_poll

15 users (6% of affected users), 22 reports.

Input thread crashes in GamepadDevice::Poll, and every report follows a controller_disconnected breadcrumb. Likely a stale device pointer is polled after a controller disconnects. Check that device handles are cleared or revalidated on disconnect, on both Android and iOS.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. vk_pipeline_cache_compile

13 users (5% of affected users), 24 reports.

Android render thread segfaults inside the Adreno Vulkan driver during vkCreateGraphicsPipelines via VkPipelineCache::Compile, almost always right after app launch. Affects Adreno 610, 612, 618 and 660 GPUs on driver 0502. Check the pipeline cache loaded at startup and consider a driver-version-aware cache invalidation or a workaround for these Adreno drivers.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. texture_release_mip_stream

12 users (5% of affected users), 13 reports.

Streaming thread crashes in TextureCache::Release during MipStreamer::UploadNextMip, right after memory_warning and texture_quality_reduced (high to medium or medium to low), on both platforms. Likely a texture released by the quality reduction while an upload is still in flight. Check synchronisation between quality downgrade and in-flight mip uploads.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 22 tool calls, 23.2s, $0.007. Stopped: finished.
