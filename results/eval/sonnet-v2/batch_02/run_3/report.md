# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | iap_purchase_callback_crash | 110 | 173 |
| 2 | texture_cache_streaming_race | 43 | 64 |
| 3 | ios_oom_low_ram | 26 | 50 |
| 4 | vk_swapchain_out_of_date | 20 | 34 |
| 5 | texture_cache_chunk_activate | 19 | 41 |
| 6 | save_inv2_chunk_assert | 17 | 93 |
| 7 | adreno_pipeline_compile_crash | 15 | 30 |

## 1. iap_purchase_callback_crash

110 users (42% of affected users), 173 reports.

Main-thread null/invalid deref in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult, on both platforms and all versions including 2.3.2. Likely the screen or object is gone when the billing callback arrives. Check lifetime and null guards on the callback.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_cache_streaming_race

43 users (16% of affected users), 64 reports.

Streaming-thread crash in TextureCache Acquire/Release from MipStreamer::UploadNextMip right after a memory_warning and texture_quality_reduced. Likely a race: the main thread frees or downgrades textures while the streaming thread uploads mips. Affects both platforms and all versions, mostly lower-RAM devices. Check locking around the quality reduction.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. ios_oom_low_ram

26 users (10% of affected users), 50 reports.

OS memory-pressure kills on iOS devices with 3GB or less (iPhone XR, SE 2, iPad 9), often after memory warnings in Citadel_02. The stack is arbitrary. Reduce the memory footprint of that scene and the texture budget on these devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

Render-thread abort because VK_ERROR_OUT_OF_DATE_KHR isn't handled in RecreateSwapchain/Present. Android Mali devices, triggered by orientation change or split-screen resize. Handle the error by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 5. texture_cache_chunk_activate

19 users (7% of affected users), 41 reports.

Main-thread segfault in TextureCache::Acquire from MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6 to c8. Almost entirely app 2.4.0, so it looks like a 2.4.0 regression that was fixed in 2.4.1. Check the texture lifetime or asset data for those chunks.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"]}`

## 6. save_inv2_chunk_assert

17 users (6% of affected users), 93 reports.

Assert 'INV2 chunk not recognised' in SaveSerializer::ReadChunk right after a cloud save download at launch. Only 17 users, who crash repeatedly, on 2.4.0 and 2.4.1. Likely a newer save format with an INV2 chunk that this build can't read. Make the reader skip unknown chunks and check the save writer.

Rule: `{"message_contains": "INV2"}`

## 7. adreno_pipeline_compile_crash

15 users (6% of affected users), 30 reports.

Render-thread SIGSEGV inside vulkan.adreno.so in vkCreateGraphicsPipelines, called from VkPipelineCache::Compile. Only Adreno GPUs with driver V@0502.0, often at launch, across all app versions. Likely a driver bug or bad pipeline cache data. Consider a driver denylist, validating the pipeline cache, or a fallback.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 17 tool calls, 19.3s, $0.063. Stopped: finished.
