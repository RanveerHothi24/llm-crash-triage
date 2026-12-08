# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | purchase_callback_crash | 110 | 173 |
| 2 | texture_cache_streaming_mem_pressure | 43 | 64 |
| 3 | oom_citadel_02 | 26 | 50 |
| 4 | vulkan_swapchain_out_of_date | 20 | 34 |
| 5 | canyon03_chunk_activate_texture | 19 | 41 |
| 6 | save_inv2_chunk_assert | 17 | 93 |
| 7 | vulkan_pipeline_compile_crash | 15 | 30 |

## 1. purchase_callback_crash

110 users (42% of affected users), 173 reports.

Null/stale pointer dereference in StoreScreen::OnPurchaseComplete when PurchaseManager dispatches the IAP result (BillingBridge on Android, main queue on iOS). Affects all platforms and versions including 2.3.2, so it isn't new in this release. Check the lifetime of the store screen or callback target when a purchase completes after the screen is gone.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_cache_streaming_mem_pressure

43 users (16% of affected users), 64 reports.

Crashes on the streaming thread in TextureCache::Acquire/Release (via MipStreamer::UploadNextMip) right after a memory_warning and a texture_quality_reduced event. Likely a race: textures are freed when quality drops while the mip streamer still uses them. Affects all platforms and versions. Check the locking around the quality-change eviction.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. oom_citadel_02

26 users (10% of affected users), 50 reports.

OS memory-pressure kills on iOS devices with 3GB or less of RAM (iPhone XR, SE 2, iPad 9) while loading or playing Citadel_02. The top frames vary because the process is killed at an arbitrary point. Reduce the Citadel_02 memory footprint or add a lower-memory quality tier for these devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. vulkan_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

Assert on an unhandled VK_ERROR_OUT_OF_DATE_KHR in VkRenderer::RecreateSwapchain/Present on Android, on Mali GPUs. It follows an orientation change or split-screen resize. Handle OUT_OF_DATE and SUBOPTIMAL by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. canyon03_chunk_activate_texture

19 users (7% of affected users), 41 reports.

Main-thread segfault in TextureCache::Acquire from MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6, c7 and c8. Almost entirely on 2.4.0, so it was probably fixed or changed in 2.4.1. Check the texture or material data for those chunks and the null return from Acquire.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"], "exception_contains": "S"}`

## 6. save_inv2_chunk_assert

17 users (6% of affected users), 93 reports.

The assertion in SaveSerializer::ReadChunk fires on an unknown 'INV2' chunk right after a cloud save is downloaded, at launch. Only 17 users are hit, with many repeat crashes each, and only on 2.4.0 and 2.4.1. Likely a newer save format is being read by a build that doesn't know it. Make the reader skip unknown chunks and check the INV2 writer.

Rule: `{"message_contains": "INV2"}`

## 7. vulkan_pipeline_compile_crash

15 users (6% of affected users), 30 reports.

Driver segfault inside vkCreateGraphicsPipelines, called from VkPipelineCache::Compile on the render thread. Adreno GPUs only, with driver version V@0502.0 in every report, and often at app launch. Suspect a bad or incompatible persisted pipeline cache on that driver. Check by invalidating the cache or working around it for that driver.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 6 turns, 15 tool calls, 20.2s, $0.085. Stopped: finished.
