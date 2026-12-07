# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_null | 76 | 157 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | mip_streamer_texture_quality_race | 29 | 45 |
| 4 | navmesh_stack_overflow | 20 | 31 |
| 5 | iap_purchase_callback_crash | 19 | 27 |
| 6 | save_inv2_chunk_unrecognised | 17 | 84 |
| 7 | oom_kill | 16 | 37 |
| 8 | gamepad_disconnect_poll | 15 | 22 |
| 9 | adreno_pipeline_compile_crash | 13 | 24 |

## 1. canyon_chunk_texture_null

76 users (29% of affected users), 157 reports.

App 2.4.0 only: crash on main thread in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6-c8. Hits all devices and platforms. Check the texture/material for those chunks and whether the fix in 2.4.1 is what removed it.

Rule: `{"frame_contains": "LevelStreamer::ActivateChunk", "top_frame_contains": "TextureCache"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android render-thread abort because VK_ERROR_OUT_OF_DATE_KHR isn't handled in Present/RecreateSwapchain after orientation change or split-screen resize. It is more common in 2.4.1 and on Mali devices. Handle the error by recreating the swapchain instead of asserting.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 3. mip_streamer_texture_quality_race

29 users (11% of affected users), 45 reports.

Streaming thread crashes in TextureCache::Acquire/Release right after memory_warning and automatic texture quality reduction. It looks like a race between the quality downgrade freeing textures and MipStreamer uploads. Check locking in the texture quality change path.

Rule: `{"thread": ["streaming"]}`

## 4. navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

AI thread stack overflow from deep recursion in NavMesh::ExpandNode, seen after harbour_02 checkpoints cp3-cp5. Make the search iterative or cap the depth.

Rule: `{"message_contains": "Stack guard"}`

## 5. iap_purchase_callback_crash

19 users (7% of affected users), 27 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete when a purchase result is dispatched after iap_purchase_started. Probably the callback runs after the screen was destroyed. Check the lifetime of the screen and callback.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. save_inv2_chunk_unrecognised

17 users (7% of affected users), 84 reports.

The assert 'INV2 chunk not recognised' fires in SaveSerializer::ReadChunk right after a cloud save download and menu open. It comes from a small number of users (17) who crash repeatedly on launch. Likely a newer save format or a corrupt save. Make the parser skip unknown chunks and check what writes INV2.

Rule: `{"message_contains": "INV2"}`

## 7. oom_kill

16 users (6% of affected users), 37 reports.

iOS low-RAM devices (<=3GB: iPhone XR, SE 2, iPad 9) killed by the OS under memory pressure, mostly after loading Citadel_02. The stack is arbitrary. Reduce the memory footprint of that scene.

Rule: `{"exception_contains": "OOM_KILL"}`

## 8. gamepad_disconnect_poll

15 users (6% of affected users), 22 reports.

Input thread crash in GamepadDevice::Poll right after controller_disconnected. Likely a use-after-free of the device object while it is still being polled. Check device removal against the polling thread.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. adreno_pipeline_compile_crash

13 users (5% of affected users), 24 reports.

Render-thread crash inside the Adreno Vulkan driver (V@0502) in vkCreateGraphicsPipelines, called from VkPipelineCache::Compile, often at launch. Only Adreno 610/612/618/660 devices are affected. Check the pipeline cache data and shader variants, and consider a driver workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 14 tool calls, 21.6s, $0.076. Stopped: finished.
