# Crash triage report

500 reports from 265 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | store_purchase_null_deref | 110 | 173 |
| 2 | texture_cache_streaming_fault | 62 | 105 |
| 3 | oom_kill_low_ram_ios | 26 | 50 |
| 4 | vk_swapchain_out_of_date | 20 | 34 |
| 5 | save_chunk_inv2 | 17 | 93 |
| 6 | adreno_pipeline_compile_crash | 15 | 30 |

## 1. store_purchase_null_deref

110 users (42% of affected users), 173 reports.

StoreScreen::OnPurchaseComplete (via PurchaseManager::DispatchResult) dereferences a null/invalid pointer on the main thread, with fault address near 0. It is the largest group (173 reports, ~110 users) across iOS and Android, all app versions, and nearly every crash follows an iap_purchase_started breadcrumb, usually with a scene change before the result returns. Check whether the store screen or purchase state is torn down or nulled while the billing callback is pending, starting with the object lifetime in purchase_manager.cpp:219 and store_screen.cpp:106.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_cache_streaming_fault

62 users (23% of affected users), 105 reports.

TextureCache::Acquire (and some TextureCache::Release) faults on the streaming thread or main thread, usually after memory_warning and texture_quality_reduced (high->medium->low) or chunk_activate events in Canyon_03. Affects a broad set of Android and iOS devices, with a heavier share on app 2.4.0. Check for a dangling texture reference or race between mip upload/eviction and quality downgrade, starting with texture_cache.cpp:225 and mip_streamer.cpp:88.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 3. oom_kill_low_ram_ios

26 users (10% of affected users), 50 reports.

The OS kills the app under memory pressure on iOS devices with 3 GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12/A13 GPUs). Kills follow a memory_warning, often during scene_load Citadel_02, and the top frame is wherever the code happened to be. Check peak memory on Citadel_02 and whether memory warnings trigger asset unloading, and consider lowering the memory budget for these devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

On Android, the render thread asserts on VK_ERROR_OUT_OF_DATE_KHR during swapchain recreation (VkRenderer::RecreateSwapchain) and does not handle the result. It is triggered by orientation_changed or window_resized in split screen, on Mali GPUs and Pixel/Galaxy devices. Check that swapchain recreation handles out-of-date results by retrying, and test rotation and split-screen transitions.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. save_chunk_inv2

17 users (6% of affected users), 93 reports.

The save loader asserts with "chunk 'INV2' not recognised" in SaveSerializer::ReadChunk while loading a save from the main menu after cloud_save_downloaded, so the crash happens at launch or continue. It affects both platforms across 2.4.0 and 2.4.1, and some users may be stuck crashing every launch. Check whether a newer save format writes INV2 chunks that the current reader does not know, and add a recovery path for unknown chunks.

Rule: `{"message_contains": "INV2"}`

## 6. adreno_pipeline_compile_crash

15 users (6% of affected users), 30 reports.

On Android Adreno GPUs with driver V@0502.0, a SIGSEGV occurs inside the vendor Vulkan driver during vkCreateGraphicsPipelines, called from VkPipelineCache::Compile on the render thread. It usually happens right after app_launch, across several app versions, which points to a driver bug or a bad pipeline cache entry. Check the pipeline cache loading and whether a driver update or a cache reset fixes it on Adreno 610, 612, 618, 730 and 660.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 19 tool calls, 22.5s, $0.007. Stopped: finished.
