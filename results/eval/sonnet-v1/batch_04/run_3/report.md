# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_null | 76 | 157 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | texture_streaming_lowmem | 29 | 45 |
| 4 | navmesh_stack_overflow | 20 | 31 |
| 5 | iap_purchase_callback | 19 | 27 |
| 6 | save_inv2_chunk | 17 | 84 |
| 7 | oom_low_ram_ios | 16 | 37 |
| 8 | gamepad_disconnect | 15 | 22 |
| 9 | adreno_pipeline_compile | 13 | 24 |

## 1. canyon_chunk_texture_null

76 users (29% of affected users), 157 reports.

2.4.0-only crash in TextureCache::Acquire from MaterialInstance::Bind during LevelStreamer::ActivateChunk on Canyon_03 chunks c6–c8. Affects all platforms. Check the Canyon_03 chunk material/texture handles and whether 2.4.1 fixed it.

Rule: `{"frame_contains": "LevelStreamer::ActivateChunk", "top_frame_contains": "TextureCache::Acquire"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android render-thread abort on unhandled VK_ERROR_OUT_OF_DATE_KHR after orientation change or split-screen resize. Handle it in Present and RecreateSwapchain by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 3. texture_streaming_lowmem

29 users (11% of affected users), 45 reports.

Streaming-thread crashes in TextureCache::Acquire/Release after a memory_warning and texture quality reduction. It looks like a race between the quality downgrade freeing textures and MipStreamer uploads. Check locking around texture eviction.

Rule: `{"any_of": [{"frame_contains": "MipStreamer"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 4. navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

Stack overflow in NavMesh::ExpandNode on the AI thread, at Harbour_02 checkpoints 3–5. The search is likely deeply recursive. Convert it to an iterative search or increase the AI thread stack size.

Rule: `{"frame_contains": "NavMesh::ExpandNode"}`

## 5. iap_purchase_callback

19 users (7% of affected users), 27 reports.

Crash in StoreScreen::OnPurchaseComplete when PurchaseManager dispatches the result on both platforms. The screen is likely destroyed or invalid when the callback arrives. Check the callback lifetime and add a null check.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. save_inv2_chunk

17 users (7% of affected users), 84 reports.

Assertion on unknown 'INV2' chunk in SaveSerializer::ReadChunk at launch after a cloud save download. Affects a few users repeatedly (17 users, 84 reports). Make the reader skip unknown chunks and check which client version wrote the save.

Rule: `{"message_contains": "INV2"}`

## 7. oom_low_ram_ios

16 users (6% of affected users), 37 reports.

OOM kills on 3GB iOS devices (iPad 9, iPhone XR, SE2), mostly after loading Citadel_02 and getting memory warnings. Reduce the memory footprint of that scene.

Rule: `{"exception_contains": "OOM_KILL"}`

## 8. gamepad_disconnect

15 users (6% of affected users), 22 reports.

Input-thread crash in GamepadDevice::Poll right after a controller disconnects. The device object is used after it is removed. Add synchronization or a validity check in InputRouter.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. adreno_pipeline_compile

13 users (5% of affected users), 24 reports.

Crash inside the Adreno Vulkan driver in vkCreateGraphicsPipelines, called from VkPipelineCache::Compile, often at app launch. Affects Adreno 6xx devices. Check for a corrupt persisted pipeline cache and the driver version.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 5 turns, 15 tool calls, 21.7s, $0.078. Stopped: finished.
