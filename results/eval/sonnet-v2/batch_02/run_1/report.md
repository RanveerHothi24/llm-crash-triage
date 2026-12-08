# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | store_purchase_callback_crash | 110 | 173 |
| 2 | texture_cache_streaming_race | 43 | 64 |
| 3 | ios_oom_kill_low_ram | 26 | 50 |
| 4 | vk_swapchain_out_of_date | 20 | 34 |
| 5 | texture_cache_chunk_activate | 19 | 41 |
| 6 | save_inv2_chunk_assert | 17 | 93 |
| 7 | adreno_pipeline_compile_crash | 15 | 30 |

## 1. store_purchase_callback_crash

110 users (42% of affected users), 173 reports.

StoreScreen::OnPurchaseComplete crashes on the main thread with a bad pointer when PurchaseManager::DispatchResult delivers a result. It happens on both platforms and all versions, and the last scene_load before the purchase is varied. Likely the store screen is gone by the time the callback arrives, so check the callback lifetime.

Rule: `{"top_frame_contains": "StoreScreen"}`

## 2. texture_cache_streaming_race

43 users (16% of affected users), 64 reports.

The streaming thread crashes in TextureCache::Acquire or Release from MipStreamer::UploadNextMip right after a memory_warning and a texture_quality_reduced event. Likely a race: textures are freed when quality drops while mip uploads are still in flight. It affects both platforms and all versions, so check locking around the quality downgrade.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. ios_oom_kill_low_ram

26 users (10% of affected users), 50 reports.

iOS devices with 3GB or less RAM (iPhone XR, SE 2, iPad 9) are killed by the OS under memory pressure. This follows memory warnings, often after the Citadel_02 load. The top frames are arbitrary. Reduce the memory footprint of Citadel_02 and the texture budget on these devices.

Rule: `{"exception_contains": "OOM"}`

## 4. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

On the render thread, VK_ERROR_OUT_OF_DATE_KHR is asserted instead of handled in RecreateSwapchain or Present. It happens on Mali Android devices after an orientation change or a split-screen resize. Handle the error by recreating the swapchain.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 5. texture_cache_chunk_activate

19 users (7% of affected users), 41 reports.

Main-thread TextureCache::Acquire crashes via MaterialInstance::Bind during LevelStreamer::ActivateChunk, on Canyon_03 chunks c6 to c8. It is almost entirely on 2.4.0, so it was probably fixed or changed in 2.4.1. Check the chunk texture setup.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"], "exception_contains": "S"}`

## 6. save_inv2_chunk_assert

17 users (6% of affected users), 93 reports.

The app asserts at launch after a cloud save download because it meets an unknown 'INV2' chunk in SaveSerializer::ReadChunk. Only 17 users, but they crash repeatedly, on 2.4.0 and 2.4.1. Likely a newer save format written by one client that the older parser can't read. Make the parser skip unknown chunks and check what writes INV2.

Rule: `{"message_contains": "INV2"}`

## 7. adreno_pipeline_compile_crash

15 users (6% of affected users), 30 reports.

SIGSEGV on the render thread inside the Adreno Vulkan driver (version V@0502.0) in vkCreateGraphicsPipelines, called from VkPipelineCache::Compile. It affects Adreno devices such as the S22, A52 and Moto G, often at launch. Check the pipeline cache data or add a driver workaround for this driver version.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 16 tool calls, 19.3s, $0.090. Stopped: finished.
