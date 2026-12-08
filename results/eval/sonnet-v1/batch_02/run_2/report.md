# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | iap_purchase_dispatch_crash | 110 | 173 |
| 2 | texture_cache_mip_streaming_race | 43 | 64 |
| 3 | oom_kill_low_ram_ios | 26 | 50 |
| 4 | vulkan_swapchain_out_of_date | 20 | 34 |
| 5 | texture_cache_chunk_activate | 19 | 41 |
| 6 | save_inv2_chunk_assert | 17 | 93 |
| 7 | adreno_pipeline_compile_crash | 15 | 30 |

## 1. iap_purchase_dispatch_crash

110 users (42% of affected users), 173 reports.

Null or dangling pointer in StoreScreen::OnPurchaseComplete, reached from PurchaseManager::DispatchResult. It is triggered by the billing callback (BillingBridge on Android, libdispatch on iOS) after iap_purchase_started. It hits all platforms and versions, including 2.3.2, and is the biggest group. Check whether the StoreScreen is destroyed or changed before the purchase callback returns.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_cache_mip_streaming_race

43 users (16% of affected users), 64 reports.

Crash on the streaming thread in TextureCache::Acquire or Release from MipStreamer::UploadNextMip. It always follows a memory_warning and a texture_quality_reduced event. Probably a race where the quality downgrade frees or evicts textures while the mip upload is still in flight. Check the locking or lifetime between the quality change and the streamer.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. oom_kill_low_ram_ios

26 users (10% of affected users), 50 reports.

OS memory-pressure kills on 3GB-RAM iOS devices (iPhone XR, SE 2, iPad 9). They follow memory_warning and often happen on Citadel_02. The top frames vary and are incidental. Reduce the memory footprint of Citadel_02 and the baseline for 3GB devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. vulkan_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

VK_ERROR_OUT_OF_DATE_KHR is asserted instead of recreating the swapchain in VkRenderer::RecreateSwapchain and Present. It happens on the render thread of Mali Android devices after an orientation change or split-screen resize. Handle OUT_OF_DATE and SUBOPTIMAL by recreating the swapchain.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 5. texture_cache_chunk_activate

19 users (7% of affected users), 41 reports.

Crash in TextureCache::Acquire on the main thread from MaterialInstance::Bind during LevelStreamer::ActivateChunk. It is limited to Canyon_03 chunks c6, c7 and c8 on 2.4.0. Likely a missing or invalid texture reference in that level's content or chunk data. Check the Canyon_03 assets and whether 2.4.1 fixed it.

Rule: `{"frame_contains": "LevelStreamer::ActivateChunk", "top_frame_contains": "TextureCache"}`

## 6. save_inv2_chunk_assert

17 users (6% of affected users), 93 reports.

Launch-time assert 'chunk INV2 not recognised' in SaveSerializer::ReadChunk, right after cloud_save_downloaded. It affects only 17 users who crash repeatedly, on 2.4.0 and 2.4.1. Probably a cloud save with a newer or unknown inventory chunk format. Make the reader skip unknown chunks and check what wrote INV2.

Rule: `{"message_contains": "INV2"}`

## 7. adreno_pipeline_compile_crash

15 users (6% of affected users), 30 reports.

SIGSEGV inside the Adreno driver (vkCreateGraphicsPipelines) called from VkPipelineCache::Compile on the render thread. It occurs only on Adreno GPUs with driver V@0502.0, often at app_launch, across all app versions. Suspect a driver bug or a corrupt or mismatched pipeline cache. Check the cache blob validation and consider a workaround for that driver version.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 5 turns, 15 tool calls, 18.3s, $0.065. Stopped: finished.
