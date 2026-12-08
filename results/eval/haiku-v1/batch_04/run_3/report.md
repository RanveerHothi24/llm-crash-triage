# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_texture_cache | 100 | 189 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | harbour_navmesh_stack_overflow | 20 | 31 |
| 4 | store_purchase_callback | 19 | 27 |
| 5 | save_chunk_inv2 | 17 | 84 |
| 6 | low_ram_oom_kill | 16 | 37 |
| 7 | gamepad_disconnect_poll | 15 | 22 |
| 8 | adreno_pipeline_compile | 13 | 24 |
| 9 | texture_release_streaming | 12 | 13 |

## 1. canyon_texture_cache

100 users (39% of affected users), 189 reports.

Crashes in TextureCache::Acquire via MaterialInstance::Bind and LevelStreamer::ActivateChunk when Canyon_03 chunks c6 to c8 activate, causing segfaults or bad access. Affects 189 reports across about 100 users, mostly on app 2.4.0 and across all RAM sizes, so it is not only a low-memory issue. Check texture cache lookup and eviction during chunk activation, and whether it is related to the texture quality downgrade path.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

The Vulkan render thread asserts on VK_ERROR_OUT_OF_DATE_KHR during swapchain recreate or present, and the error is not handled. It follows orientation changes or split-screen window resizes. Affects 58 Android reports (Mali and Galaxy/Pixel devices) across 39 users. Check the swapchain recreate path and handle OUT_OF_DATE as a recreate-and-retry, not an assert.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 3. harbour_navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

NavMesh::ExpandNode recurses on the AI thread and overflows the stack (stack guard page hit) or segfaults on Harbour_02 at checkpoints 3 to 5. Affects 31 reports across about 20 users on iOS and Android, across app versions 2.3.2 to 2.4.1. Check whether the expansion is recursive without a depth limit or visited set, and consider moving it off the small AI-thread stack.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 4. store_purchase_callback

19 users (7% of affected users), 27 reports.

Crashes in StoreScreen::OnPurchaseComplete through PurchaseManager::DispatchResult and the billing callback, with a bad-address dereference. Mostly reported right after iap_purchase_started. Affects 27 reports across about 19 users, both platforms. Check the purchase callback for a dangling reference to the store screen when the screen is closed or the scene changes before the result arrives.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. save_chunk_inv2

17 users (7% of affected users), 84 reports.

Save deserializer asserts 'chunk INV2 not recognised' (save_serializer.cpp) while reading a cloud save right after cloud_save_downloaded, so the app aborts on the main menu. Affects 84 reports across 17 users on both iOS and Android, mostly app 2.4.0/2.4.1. Check the cloud save format/version handling and whether a newer save writer emits the INV2 chunk that older readers don't know.

Rule: `{"message_contains": "INV2"}`

## 6. low_ram_oom_kill

16 users (6% of affected users), 37 reports.

iOS devices with 3GB RAM or less (iPad 9th gen, iPhone XR, iPhone SE) are terminated by the OS under memory pressure, usually after loading Citadel_02 or after memory_warning events. Affects 37 reports across 16 users, all iOS. Check the memory budget on low-RAM devices, asset sizes for Citadel_02, and how the game responds to memory warnings.

Rule: `{"exception_contains": "OOM_KILL"}`

## 7. gamepad_disconnect_poll

15 users (6% of affected users), 22 reports.

The input thread dereferences a freed controller in GamepadDevice::Poll after a controller_disconnected event. Affects 22 reports across 15 users, mostly Android (Galaxy A52, Moto G Power). Check device removal, which should invalidate the handle before the next poll.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. adreno_pipeline_compile

13 users (5% of affected users), 24 reports.

Segfault inside the Adreno driver (vkCreateGraphicsPipelines) on the render thread via VkPipelineCache::Compile, mostly at app_launch. Affects 24 reports across 13 users, all Android on Adreno 6xx GPUs. Check the pipeline cache load path and whether a stale or corrupt cache blob is being fed to the driver, and whether the driver version needs a workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. texture_release_streaming

12 users (5% of affected users), 13 reports.

Streaming thread segfaults or bad-accesses in TextureCache::Release from MipStreamer::UploadNextMip after memory_warning and texture_quality_reduced events. Affects 13 reports across 12 users, mostly iOS A16 devices. Check the use-after-release when the quality level is dropped mid-upload. This may share a root cause with canyon_texture_cache, so compare them.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 6 turns, 21 tool calls, 22.9s, $0.006. Stopped: finished.
