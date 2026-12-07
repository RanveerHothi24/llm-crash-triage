# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | purchase_callback_crash | 110 | 173 |
| 2 | texture_streaming_race | 43 | 64 |
| 3 | oom_kill_low_ram | 26 | 50 |
| 4 | vk_swapchain_out_of_date | 20 | 34 |
| 5 | canyon03_chunk_texture_null | 19 | 41 |
| 6 | save_inv2_chunk_assert | 17 | 93 |
| 7 | adreno_pipeline_compile_crash | 15 | 30 |

## 1. purchase_callback_crash

110 users (42% of affected users), 173 reports.

Null or dangling pointer in StoreScreen::OnPurchaseComplete, reached from PurchaseManager::DispatchResult after an IAP callback. It hits all platforms and versions, including 2.3.2. Check the lifetime of the StoreScreen when the billing result arrives after a scene change.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_streaming_race

43 users (16% of affected users), 64 reports.

The streaming thread crashes in TextureCache::Acquire or Release right after a memory warning and a texture quality reduction. Likely a race between the quality downgrade freeing textures and MipStreamer uploads. Check locking or ref-counting.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. oom_kill_low_ram

26 users (10% of affected users), 50 reports.

The OS kills the process under memory pressure on 3GB iOS devices (iPhone XR, SE 2, iPad 9). It follows memory warnings, often when loading Citadel_02. The stack is arbitrary. Reduce the memory footprint of that scene on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

VK_ERROR_OUT_OF_DATE_KHR is not handled in VkRenderer::RecreateSwapchain or Present on the render thread. It happens on Android Mali devices after an orientation change or split-screen resize. Recreate the swapchain instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. canyon03_chunk_texture_null

19 users (7% of affected users), 41 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6 to c8. It is almost entirely on 2.4.0, so it looks like a content or asset regression there. Check the texture references for those chunks.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"], "none_of": [{"exception_contains": "OOM"}]}`

## 6. save_inv2_chunk_assert

17 users (6% of affected users), 93 reports.

The save serializer asserts on an unknown 'INV2' chunk right after a cloud save download at startup. It affects only 17 users, who crash repeatedly, on 2.4.0 and 2.4.1. Probably a newer save format or a corrupt save. Make the reader skip unknown chunks.

Rule: `{"message_contains": "INV2"}`

## 7. adreno_pipeline_compile_crash

15 users (6% of affected users), 30 reports.

A SIGSEGV inside the Adreno Vulkan driver (V@0502 and 0615 versions) in vkCreateGraphicsPipelines, called from VkPipelineCache::Compile on the render thread. It often happens at app launch, on Galaxy S22, A52 and Moto G devices. Check the pipeline cache data and shaders, or add a driver workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 16 tool calls, 22.8s, $0.096. Stopped: finished.
