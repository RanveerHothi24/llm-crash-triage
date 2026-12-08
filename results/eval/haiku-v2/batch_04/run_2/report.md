# Crash triage report

500 reports from 259 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_cache_canyon_segv | 100 | 189 |
| 2 | vk_swapchain_out_of_date | 39 | 58 |
| 3 | navmesh_stack_overflow | 20 | 31 |
| 4 | iap_purchase_callback | 19 | 27 |
| 5 | save_chunk_inv2_assert | 17 | 84 |
| 6 | low_ram_memory_kill | 16 | 37 |
| 7 | gamepad_disconnect_poll | 15 | 22 |
| 8 | adreno_pipeline_compile | 13 | 24 |
| 9 | mip_streamer_release | 12 | 13 |

## 1. texture_cache_canyon_segv

100 users (39% of affected users), 189 reports.

Largest group: main and streaming thread access violations in TextureCache::Acquire, via MaterialInstance::Bind and LevelStreamer::ActivateChunk while streaming Canyon_03 chunks c6 to c8. Many were preceded by texture_quality_reduced or memory_warning, and mostly on app 2.4.0. Check whether textures evicted during quality reduction are still referenced by materials, and whether the Canyon chunk unload races with acquire.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 2. vk_swapchain_out_of_date

39 users (15% of affected users), 58 reports.

Android-only render-thread SIGABRT: VK_ERROR_OUT_OF_DATE_KHR is not handled during swapchain present or recreate. It fires after orientation_changed or split-screen window resize, on Mali and Galaxy/Pixel devices. Check the swapchain recreate path and make sure out-of-date results trigger a recreate instead of an assert.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE_KHR"}`

## 3. navmesh_stack_overflow

20 users (8% of affected users), 31 reports.

AI-thread crash in NavMesh::ExpandNode, a recursive expansion that overflows the stack (guard page hit) or hits an access violation. It happens around Harbour_02 checkpoints cp3 to cp5, mostly on iOS iPhone 12 class devices and some Android. Check whether ExpandNode is recursive without a depth limit or visited set, and whether it runs on a thread with a small stack.

Rule: `{"frame_contains": "NavMesh::ExpandNode"}`

## 4. iap_purchase_callback

19 users (7% of affected users), 27 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult, right after iap_purchase_started. The callback likely fires after the store screen has been destroyed (use-after-free on a dangling screen pointer). Check the purchase callback's lifetime handling on both iOS and Android billing bridges.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. save_chunk_inv2_assert

17 users (7% of affected users), 84 reports.

Save deserializer asserts with "chunk 'INV2' not recognised" on the main thread right after cloud_save_downloaded at the menu, so the game aborts on launch. Spread across Android and iOS and across app 2.4.0/2.4.1, so it looks like a save format change that older builds can't read. Check the cloud save format version and whether 2.4.x writes INV2 chunks that the reader doesn't know.

Rule: `{"message_contains": "INV2"}`

## 6. low_ram_memory_kill

16 users (6% of affected users), 37 reports.

iOS-only OS kills under memory pressure on 3GB devices (iPad 9th gen, iPhone XR, SE 2nd gen). They happen after memory_warning, mostly during Citadel_02 scene load, and the stack location is incidental. Check peak memory during Citadel_02 load and whether asset loading and memory warnings are handled before the OS kills the app.

Rule: `{"exception_contains": "OOM"}`

## 7. gamepad_disconnect_poll

15 users (6% of affected users), 22 reports.

Input-thread SIGSEGV in GamepadDevice::Poll, nearly always right after controller_disconnected. Spread across Android and iOS and across versions. Check for a stale controller handle that is still polled after the device is removed.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. adreno_pipeline_compile

13 users (5% of affected users), 24 reports.

Android render-thread SIGSEGV inside the Adreno vendor driver (vkCreateGraphicsPipelines) during VkPipelineCache::Compile. Mostly at app_launch, on Adreno 6xx devices with driver V@0502.0 and on low RAM. Check the pipeline cache blob and shader compile path against this driver version, and consider a driver-specific workaround or cache reset.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. mip_streamer_release

12 users (5% of affected users), 13 reports.

Streaming-thread crash in TextureCache::Release via MipStreamer::UploadNextMip, after memory_warning and texture_quality_reduced. It looks like a race where mips are released while the upload thread still uses them. Check the same texture-eviction path as the Canyon group, since they probably share a root cause.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 19 tool calls, 23.2s, $0.006. Stopped: finished.
