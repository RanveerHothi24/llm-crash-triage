# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | store_purchase_crash | 110 | 173 |
| 2 | texture_streaming_segv | 59 | 95 |
| 3 | oom_memory_pressure | 26 | 50 |
| 4 | vk_swapchain_out_of_date | 20 | 34 |
| 5 | save_chunk_inv2_assert | 17 | 93 |
| 6 | adreno_pipeline_compile | 15 | 30 |
| 7 | texture_release_streaming | 9 | 10 |

## 1. store_purchase_crash

110 users (42% of affected users), 173 reports.

StoreScreen::OnPurchaseComplete crashes on the main thread (SIGSEGV/EXC_BAD_ACCESS) through PurchaseManager::DispatchResult, right after iap_purchase_started and a scene load (Harbour, Canyon, Citadel, Tutorial). It affects both platforms and all app versions (173 reports, 110 users), so it is the largest single bug. Check the purchase callback's handling of a null or stale result and whether the store screen can be torn down before the billing callback returns, starting with the Android BillingBridge onResult path.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_streaming_segv

59 users (22% of affected users), 95 reports.

TextureCache::Acquire segfaults via MaterialInstance::Bind and LevelStreamer::ActivateChunk, mostly on the streaming thread and sometimes on main. It comes after texture_quality_reduced steps (high->medium->low) and chunk_activate on canyon_03 chunks, often after a memory_warning (95 reports, 59 users, both platforms, mostly 2.4.0). Check whether texture handles are freed or invalidated by the quality downgrade while chunk activation still uses them.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 3. oom_memory_pressure

26 users (10% of affected users), 50 reports.

The OS kills the app under memory pressure (OOM_KILL) on iOS devices with at most 3 GB RAM (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12/A13 GPUs). Almost every kill follows a memory_warning, mostly during scene_load Citadel_02, and the stacks land in physics, rendering, texture and audio code wherever allocation happened. Check peak memory on Citadel_02 and respond to memory_warning by shedding caches on low-RAM devices.

Rule: `{"exception_contains": "OOM"}`

## 4. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

The render thread asserts on VK_ERROR_OUT_OF_DATE_KHR in VkRenderer::RecreateSwapchain/Present, all on Android (Pixel 8, Galaxy S10, Mali GPUs). It follows orientation_changed or window_resized to split_screen (34 reports, 20 users). Check that the swapchain is recreated on out-of-date results instead of asserting, and that orientation and split-screen changes are handled.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. save_chunk_inv2_assert

17 users (6% of affected users), 93 reports.

Assert::Fail fires on launch from SaveSerializer when cloud save data downloaded at startup contains an unrecognised chunk 'INV2'. It hits 93 reports from 17 users on app 2.4.0 and 2.4.1, mostly Android (and some iOS 17.6), and it crashes on every menu open after the download. Check whether a newer save format is being written or served by the cloud, and whether the serializer should skip unknown chunks instead of asserting.

Rule: `{"message_contains": "INV2"}`

## 6. adreno_pipeline_compile

15 users (6% of affected users), 30 reports.

A SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile on the render thread. It mostly happens right after app_launch on Android devices with Adreno 610/612/618/730 GPUs on driver V@0502.0, across Android 12 to 16 (30 reports, 15 users). Check for a driver bug triggered by pipeline cache contents, and consider a driver-version workaround or disabling the pipeline cache on those GPUs.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 7. texture_release_streaming

9 users (3% of affected users), 10 reports.

The same texture streaming bug, seen in TextureCache::Release from MipStreamer::UploadNextMip on the streaming thread. It follows memory_warning and texture_quality_reduced events (10 reports, 9 users, both platforms). Fix it together with texture_streaming_segv by checking the release/upload race during quality downgrades.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 16 tool calls, 19.8s, $0.006. Stopped: finished.
