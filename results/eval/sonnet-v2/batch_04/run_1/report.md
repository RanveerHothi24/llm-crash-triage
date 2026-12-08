# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_acquire | 76 | 157 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | streaming_texture_race | 29 | 45 |
| 4 | navmesh_stack_overflow | 20 | 31 |
| 5 | iap_purchase_callback | 19 | 27 |
| 6 | save_chunk_INV2 | 17 | 84 |
| 7 | oom_kill | 16 | 37 |
| 8 | gamepad_disconnect_poll | 15 | 22 |
| 9 | adreno_pipeline_compile | 13 | 24 |

## 1. canyon_chunk_texture_acquire

76 users (29% of affected users), 157 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6-c8. Almost entirely 2.4.0, on both platforms. Check the texture cache changes in 2.4.0 and chunk material setup; 2.4.1 appears to have fixed it.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"], "none_of": [{"exception_contains": "OOM_KILL"}]}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Render-thread abort on unhandled VK_ERROR_OUT_OF_DATE_KHR in RecreateSwapchain/Present after orientation change or split-screen resize. Android Mali devices only (Galaxy A14, Pixel 6/8), mostly 2.4.1. Handle out-of-date by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 3. streaming_texture_race

29 users (11% of affected users), 45 reports.

Streaming-thread crashes in TextureCache::Acquire/Release after memory_warning and texture_quality_reduced. Probably a race between quality-reduction eviction and MipStreamer uploads. Affects all versions and both platforms.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 4. navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

Stack overflow from deep recursion in NavMesh::ExpandNode on the AI thread in Harbour_02 after checkpoints 3-5. Make the search iterative or cap its depth.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 5. iap_purchase_callback

19 users (7% of affected users), 27 reports.

Null or dangling access in StoreScreen::OnPurchaseComplete when the purchase result is dispatched on the main thread after iap_purchase_started. Likely the screen was torn down, for example by a scene change, before the callback ran. Guard or cancel the callback.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. save_chunk_INV2

17 users (7% of affected users), 84 reports.

Assertion on launch at the main menu after cloud_save_downloaded: save chunk 'INV2' not recognised in SaveSerializer::ReadChunk. Few users (17) repeating the crash, so likely a bad or newer-format cloud save. Make the reader skip unknown chunks and check what writes INV2.

Rule: `{"message_contains": "INV2"}`

## 7. oom_kill

16 users (6% of affected users), 37 reports.

OS memory-pressure kills on low-RAM (<=3GB) iOS devices (iPad 9th gen, iPhone XR, SE) after loading Citadel_02. Stack location is arbitrary. Reduce memory footprint of that scene.

Rule: `{"exception_contains": "OOM_KILL"}`

## 8. gamepad_disconnect_poll

15 users (6% of affected users), 22 reports.

Input-thread SEGV in GamepadDevice::Poll right after controller_disconnected. Likely use-after-free of the device object while polling. Add synchronization or invalidate the device safely on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. adreno_pipeline_compile

13 users (5% of affected users), 24 reports.

Crash inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile on the render thread, often at app launch. Affects Adreno 610/612/618/660 devices. Check for a bad pipeline cache blob or a driver workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 17 tool calls, 23.8s, $0.093. Stopped: finished.
