# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_cache_canyon_streaming | 100 | 189 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | navmesh_expand_stack_overflow | 20 | 31 |
| 4 | store_purchase_callback | 19 | 27 |
| 5 | save_chunk_inv2_assert | 17 | 84 |
| 6 | oom_citadel_low_ram | 16 | 37 |
| 7 | gamepad_poll_disconnect | 15 | 22 |
| 8 | adreno_pipeline_cache_compile | 13 | 24 |
| 9 | texture_release_mip_streaming | 12 | 13 |

## 1. texture_cache_canyon_streaming

100 users (39% of affected users), 189 reports.

TextureCache::Acquire dereferences a bad pointer through MaterialInstance::Bind while LevelStreamer activates Canyon_03 chunks c6 to c8, on both platforms and across many GPUs. Heavily concentrated on app 2.4.0 (169 of 189), and texture_quality_reduced events often precede it. Check the texture cache lifetime and race during chunk activation, and whether the 2.4.0 change to streaming or texture quality caused it.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

On Android, the render thread asserts on VK_ERROR_OUT_OF_DATE_KHR during swapchain recreation after an orientation change or split-screen window resize, because the result is not handled. Affects 58 reports across 39 users, mostly Galaxy A14, Pixel 8 and Pixel 6, with Mali GPUs and app 2.4.1. Check the swapchain recreate and present path for handling OUT_OF_DATE by rebuilding the swapchain.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 3. navmesh_expand_stack_overflow

20 users (8% of affected users), 31 reports.

NavMesh::ExpandNode recurses without a bound on the AI thread after checkpoints in Harbour_02, overflowing the stack (stack guard page hit). Affects 31 reports across 20 users on iOS and Android, spread over all app versions. Check the recursion in NavMesh::ExpandNode for a missing visited set or depth limit, and test the path from harbour_02 checkpoints 3 to 5.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 4. store_purchase_callback

19 users (7% of affected users), 27 reports.

The purchase completion callback in StoreScreen::OnPurchaseComplete crashes on the main thread after an iap_purchase_started event, often when a scene load happens around the purchase. Affects 27 reports across 19 users, on both platforms. Check the purchase result dispatch (the Android BillingBridge onResult and the iOS main queue callback) for use of a store screen or object that was already destroyed.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. save_chunk_inv2_assert

17 users (7% of affected users), 84 reports.

SaveSerializer::ReadChunk hits an assert on 'INV2' chunk type it doesn't recognise, right after cloud_save_downloaded at launch, so the game aborts on the main thread every time. Affects 84 reports across 17 users on both platforms, mostly app 2.4.0 and 2.4.1. Check the cloud save format change (new INV2 chunk written by a newer build or server) and whether the reader handles unknown or newer chunk versions.

Rule: `{"message_contains": "chunk 'INV2' not recognised"}`

## 6. oom_citadel_low_ram

16 users (6% of affected users), 37 reports.

iOS devices with about 3GB RAM (iPad 9th gen, iPhone XR, iPhone SE 2nd gen) are killed by the OS under memory pressure, usually after a memory_warning during scene_load Citadel_02. Stack top frames vary (texture, particles, physics), so the stack tells little. Check peak memory on Citadel_02 for low-RAM iOS devices and whether the memory_warning handler frees enough.

Rule: `{"message_contains": "memory pressure"}`

## 7. gamepad_poll_disconnect

15 users (6% of affected users), 22 reports.

The input thread polls a gamepad that was disconnected, and the stale device pointer faults in GamepadDevice::Poll. Affects 22 reports across 15 users on Android (Galaxy A52, Moto G Power) and iOS, always after controller_disconnected. Check that device handles are cleared or revalidated on disconnect and that polling is stopped on the input thread.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. adreno_pipeline_cache_compile

13 users (5% of affected users), 24 reports.

On Android Adreno GPUs, VkPipelineCache::Compile faults inside the vendor driver's vkCreateGraphicsPipelines, almost always right after app_launch on the render thread. Affects 24 reports across 13 users, Adreno 610, 612, 618 and 660 on driver V@0502.0. Check for a corrupted or incompatible pipeline cache file on launch and for a driver-specific workaround or cache invalidation.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. texture_release_mip_streaming

12 users (5% of affected users), 13 reports.

The streaming thread releases or uploads mips for textures that were already freed during a memory-pressure texture quality reduction (high to medium or medium to low), causing a bad-pointer fault. Affects 13 reports across 12 users, mostly on iOS A16 devices. Check the ordering between texture quality downgrades and in-flight mip uploads in MipStreamer::UploadNextMip.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 18 tool calls, 20.6s, $0.006. Stopped: finished.
