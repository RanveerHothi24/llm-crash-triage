# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | store_purchase_callback_crash | 110 | 173 |
| 2 | texture_cache_mip_streaming_race | 43 | 64 |
| 3 | canyon03_chunk_texture_null | 29 | 51 |
| 4 | oom_kill_low_ram_citadel | 24 | 40 |
| 5 | vk_swapchain_out_of_date | 20 | 34 |
| 6 | save_inv2_chunk_assert | 17 | 93 |
| 7 | adreno_pipeline_compile_crash | 15 | 30 |

## 1. store_purchase_callback_crash

110 users (42% of affected users), 173 reports.

Null/dangling pointer in StoreScreen::OnPurchaseComplete when PurchaseManager::DispatchResult delivers an IAP result (BillingBridge on Android, main queue on iOS). Biggest group, across all versions and devices. Check the StoreScreen lifetime when a purchase completes after the screen or scene has changed.

Rule: `{"top_frame_contains": "StoreScreen"}`

## 2. texture_cache_mip_streaming_race

43 users (16% of affected users), 64 reports.

The streaming thread crashes in TextureCache::Acquire/Release during MipStreamer uploads right after a memory warning and a texture quality reduction. Probably a race: textures are freed while the mip streamer still holds them. Check synchronisation when the quality drops.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. canyon03_chunk_texture_null

29 users (11% of affected users), 51 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6-c8, mostly on 2.4.0. Likely a missing or bad texture asset or material in those chunks. About 10 reports here are OOM kills.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"]}`

## 4. oom_kill_low_ram_citadel

24 users (9% of affected users), 40 reports.

iOS OOM kills on 3GB devices (iPhone XR, SE 2, iPad 9) after memory warnings, often when loading Citadel_02. The top frames are varied because the OS kills the process, not a code bug. Reduce the memory footprint of Citadel_02 and add lower-quality asset tiers for low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 5. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

VK_ERROR_OUT_OF_DATE_KHR is asserted in VkRenderer::RecreateSwapchain and Present on Mali Android devices after orientation change or split-screen resize. Handle it by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 6. save_inv2_chunk_assert

17 users (6% of affected users), 93 reports.

The SaveSerializer asserts on an unknown 'INV2' chunk right after cloud_save_downloaded at launch. Few users (17) crash repeatedly, only on 2.4.x. Likely a newer-format save is being read by code that doesn't know INV2. Check the save versioning and make the reader skip unknown chunks.

Rule: `{"message_contains": "INV2"}`

## 7. adreno_pipeline_compile_crash

15 users (6% of affected users), 30 reports.

The Adreno Vulkan driver crashes inside vkCreateGraphicsPipelines from VkPipelineCache::Compile. Android only, on Adreno 6xx/7xx with driver V@0502, often at launch. Check the pipeline cache data and shader state, and consider a driver-specific workaround.

Rule: `{"top_frame_contains": "VkPipelineCache"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 5 turns, 14 tool calls, 18.6s, $0.086. Stopped: finished.
