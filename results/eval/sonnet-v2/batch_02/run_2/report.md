# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | iap_purchase_callback_crash | 110 | 173 |
| 2 | texture_streaming_race_quality_reduce | 43 | 64 |
| 3 | ios_oom_low_ram | 26 | 50 |
| 4 | vk_swapchain_out_of_date | 20 | 34 |
| 5 | texture_chunk_activate_canyon03 | 19 | 41 |
| 6 | save_inv2_chunk_assert | 17 | 93 |
| 7 | adreno_pipeline_compile_crash | 15 | 30 |

## 1. iap_purchase_callback_crash

110 users (42% of affected users), 173 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult on both platforms and all versions. Likely the callback fires after the store screen is destroyed or with a null result. Check lifetime of the screen versus the billing callback.

Rule: `{"top_frame_contains": "StoreScreen"}`

## 2. texture_streaming_race_quality_reduce

43 users (16% of affected users), 64 reports.

Streaming-thread crash in TextureCache Acquire/Release right after a memory warning and texture quality reduction. This looks like a race or use-after-free between the quality downgrade and the mip uploader. Check the locking around the texture eviction.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. ios_oom_low_ram

26 users (10% of affected users), 50 reports.

OS memory-pressure kills on 3GB iOS devices (iPhone XR, SE 2, iPad 9) after memory warnings, often following Citadel_02 loads. The stacks are scattered. Reduce the memory footprint for low-RAM devices.

Rule: `{"exception_contains": "OOM"}`

## 4. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

The render thread aborts on unhandled VK_ERROR_OUT_OF_DATE_KHR on Android Mali devices after rotation or split-screen resize. Handle this result in RecreateSwapchain and Present by recreating the swapchain.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 5. texture_chunk_activate_canyon03

19 users (7% of affected users), 41 reports.

Main-thread TextureCache::Acquire crash from MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6-c8, only in 2.4.0. Likely a missing or bad texture asset in those chunks, fixed in 2.4.1. Check the chunk data.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"]}`

## 6. save_inv2_chunk_assert

17 users (6% of affected users), 93 reports.

Assertion on unknown 'INV2' save chunk at launch after cloud_save_downloaded, in 2.4.0/2.4.1 only, from a few users who crash repeatedly. A newer save format is likely being read by the serializer. Handle unknown chunks gracefully and check the cloud save writer.

Rule: `{"message_contains": "INV2"}`

## 7. adreno_pipeline_compile_crash

15 users (6% of affected users), 30 reports.

The render thread crashes inside the Adreno Vulkan driver in vkCreateGraphicsPipelines, called from VkPipelineCache::Compile. It happens on Adreno 6xx/7xx with the V@0502 driver. Check the pipeline cache data and the shader being compiled, and consider a workaround for that driver.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 17 tool calls, 19.0s, $0.061. Stopped: finished.
