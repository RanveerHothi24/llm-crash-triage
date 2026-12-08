# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | store_purchase_crash | 110 | 173 |
| 2 | texture_streaming_segfault | 59 | 95 |
| 3 | ios_low_ram_oom | 26 | 50 |
| 4 | vk_swapchain_out_of_date | 20 | 34 |
| 5 | save_chunk_inv2 | 17 | 93 |
| 6 | adreno_pipeline_compile | 15 | 30 |
| 7 | texture_release_streaming | 9 | 10 |

## 1. store_purchase_crash

110 users (42% of affected users), 173 reports.

StoreScreen::OnPurchaseComplete segfaults on the main thread via PurchaseManager::DispatchResult when an IAP result arrives, most often after scene loads (Harbour, Canyon, Citadel). Affects both platforms across all app versions (173 reports, 110 users, including Android BillingBridge onResult). Check for a null or stale store screen/purchase pointer when the billing callback fires after the screen or scene has changed.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_streaming_segfault

59 users (22% of affected users), 95 reports.

TextureCache::Acquire faults via LevelStreamer::ActivateChunk / MaterialInstance::Bind, mostly in Canyon_03 chunks c6 to c8, after texture quality was dropped from high to medium or low under memory pressure. Affects Android and iOS, mostly 2.4.0 (95 reports, 59 users). Check for a race between texture quality changes and chunk activation that leaves dangling texture handles.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 3. ios_low_ram_oom

26 users (10% of affected users), 50 reports.

iOS devices with about 3GB RAM (iPhone XR, iPhone SE 2nd gen, iPad 9th gen) are killed by the OS under memory pressure, almost always after a memory_warning, while in Citadel_02 or during rendering, physics, or particle updates. Check peak memory use in Citadel_02 and whether warnings trigger a real unload of assets on low-RAM devices.

Rule: `{"exception_contains": "OOM"}`

## 4. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

On Android, the render thread asserts because VK_ERROR_OUT_OF_DATE_KHR from swapchain recreation is not handled after orientation changes or split-screen resize. Affects Mali GPU devices like Pixel 8, Galaxy S10 and Galaxy A14 (34 reports, 20 users). Check that RecreateSwapchain handles out-of-date results and recreates the swapchain instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE_KHR"}`

## 5. save_chunk_inv2

17 users (6% of affected users), 93 reports.

Assert 'chunk INV2 not recognised' in save_serializer.cpp aborts the app right after a cloud save download and menu open. Seen on 2.4.0 and 2.4.1 on both platforms (93 reports, 17 users), so one or a few users are likely hitting it repeatedly. Check the cloud save format/version (INV2 chunk writer vs. reader) and the cloud-save migration path.

Rule: `{"message_contains": "chunk 'INV2'"}`

## 6. adreno_pipeline_compile

15 users (6% of affected users), 30 reports.

On Adreno GPU Android devices (Galaxy S22, A52, Moto G Power, Redmi Note 10), the Vulkan driver segfaults inside vkCreateGraphicsPipelines during VkPipelineCache::Compile on the render thread, often right after app launch. Likely a driver crash triggered by the pipeline cache. Check the driver versions (V@0502.0 seen in most cases) and consider a pipeline cache reset or a driver workaround (30 reports, 15 users).

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 7. texture_release_streaming

9 users (3% of affected users), 10 reports.

TextureCache::Release on the streaming thread (MipStreamer::UploadNextMip) faults after memory warnings and texture quality reduction. This is the same use-after-release family as texture_streaming_segfault and may share a fix. Affects low-RAM Android and older iPhones (10 reports).

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 7 turns, 16 tool calls, 19.8s, $0.005. Stopped: finished.
