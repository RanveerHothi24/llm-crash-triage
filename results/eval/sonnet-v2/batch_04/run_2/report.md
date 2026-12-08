# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_cache_canyon_chunk | 76 | 157 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | texture_streaming_quality_reduce | 29 | 45 |
| 4 | navmesh_stack_overflow | 20 | 31 |
| 5 | store_purchase_callback | 19 | 27 |
| 6 | save_inv2_chunk | 17 | 84 |
| 7 | oom_kill | 16 | 37 |
| 8 | gamepad_disconnect | 15 | 22 |
| 9 | adreno_pipeline_compile | 13 | 24 |

## 1. texture_cache_canyon_chunk

76 users (29% of affected users), 157 reports.

Main-thread null/invalid deref in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for canyon_03 chunks c6-c8. Only app 2.4.0, both platforms, so likely a regression fixed or changed in 2.4.1. Check the texture lifetime and chunk asset for canyon_03.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"], "frame_contains": "ActivateChunk", "none_of": [{"exception_contains": "OOM"}]}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android render-thread assert: VK_ERROR_OUT_OF_DATE_KHR is not handled in VkRenderer::Present/RecreateSwapchain after orientation change or split-screen resize. Mali GPUs, mostly 2.4.1. Treat OUT_OF_DATE as a signal to recreate the swapchain instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 3. texture_streaming_quality_reduce

29 users (11% of affected users), 45 reports.

Crashes on the streaming thread in TextureCache::Acquire/Release right after a memory_warning and texture_quality_reduced. Probably a race between the quality downgrade evicting textures and MipStreamer uploads. Affects all versions, including 2.4.1.

Rule: `{"thread": ["streaming"]}`

## 4. navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

Stack overflow from unbounded recursion in NavMesh::ExpandNode on the AI thread, in Harbour_02 after checkpoints cp3-cp5. All versions and both platforms. Make the search iterative or add a depth limit.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 5. store_purchase_callback

19 users (7% of affected users), 27 reports.

Invalid access in StoreScreen::OnPurchaseComplete when the purchase result is dispatched on the main thread after iap_purchase_started. Likely the callback fires after the screen is destroyed or with a null reference. Check the lifetime of the store screen and the callback.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. save_inv2_chunk

17 users (7% of affected users), 84 reports.

Assertion on startup at the main menu after a cloud save download. The serializer doesn't recognise the 'INV2' chunk, so it is likely a newer save format read by older code or a mismatched format. Affects only 17 users, who crash repeatedly. Make the reader skip unknown chunks and check the cloud save version.

Rule: `{"message_contains": "INV2"}`

## 7. oom_kill

16 users (6% of affected users), 37 reports.

OS memory-pressure kills on iOS devices with 3GB RAM or less (iPad 9th gen, iPhone XR, SE2), mostly after loading Citadel_02 and after memory warnings. The stacks are random. Reduce the memory footprint of the Citadel_02 scene on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 8. gamepad_disconnect

15 users (6% of affected users), 22 reports.

Input-thread crash in GamepadDevice::Poll right after controller_disconnected. Use-after-free of the device on disconnect. Check the locking between the disconnect handler and the poll loop.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. adreno_pipeline_compile

13 users (5% of affected users), 24 reports.

Render-thread SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile, often at app_launch. Adreno 610-660 devices only. Suspect a corrupt or incompatible pipeline cache blob or a driver bug, so validate or discard the cache.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 7 turns, 17 tool calls, 27.3s, $0.093. Stopped: finished.
