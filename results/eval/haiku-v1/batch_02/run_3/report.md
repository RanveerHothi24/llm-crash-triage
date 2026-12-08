# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | iap_purchase_completion | 110 | 173 |
| 2 | texture_streaming_segv | 59 | 95 |
| 3 | ios_low_ram_oom | 26 | 50 |
| 4 | swapchain_out_of_date_render | 20 | 34 |
| 5 | save_chunk_inv2_assert | 17 | 93 |
| 6 | vk_pipeline_cache_segv | 15 | 30 |
| 7 | texture_release_segv | 9 | 10 |

## 1. iap_purchase_completion

110 users (42% of affected users), 173 reports.

173 reports (110 users, both platforms, all app versions) crash in StoreScreen::OnPurchaseComplete -> PurchaseManager::DispatchResult on the main thread, right after iap_purchase_started (Android stack goes through BillingBridge JNI onResult). Likely the billing callback touches a store/purchase object that is null or stale after the purchase flow or scene change. Check the purchase result-dispatch lifetime and null handling first, and reproduce with a purchase followed by a scene load.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_streaming_segv

59 users (22% of affected users), 95 reports.

95 SIGSEGV/EXC_BAD_ACCESS reports (59 users, both platforms) in TextureCache::Acquire -> MaterialInstance::Bind / MipStreamer::UploadNextMip, mostly on the streaming thread. They follow texture_quality_reduced (high->medium->low) or chunk_activate on Canyon_03 chunks, which points to a use-after-free or stale texture handle when quality is lowered during streaming. Check texture handle lifetime across quality changes and chunk unload/activate ordering.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 3. ios_low_ram_oom

26 users (10% of affected users), 50 reports.

50 iOS OOM kills (26 users) on devices with 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12/A13 GPUs), almost always after memory_warning and during scene_load Citadel_02. Heavy allocations in rendering, physics, particles, and audio are the likely cause. Check peak memory on Citadel_02 and respond to memory_warning by releasing caches and lowering quality on low-RAM devices.

Rule: `{"message_contains": "memory pressure"}`

## 4. swapchain_out_of_date_render

20 users (8% of affected users), 34 reports.

34 Android SIGABRT reports (20 users, mostly Pixel 8 and Mali GPUs) on the render thread; VkRenderer::RecreateSwapchain asserts on VK_ERROR_OUT_OF_DATE_KHR after orientation_changed or split-screen window_resized. The swapchain recreate path does not handle out-of-date results. Check the resize/rotation handling and handle OUT_OF_DATE by recreating and retrying instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. save_chunk_inv2_assert

17 users (6% of affected users), 93 reports.

93 SIGABRT reports (17 users, Android and iOS, versions 2.4.0 and 2.4.1) fire 'chunk INV2 not recognised' in save_serializer.cpp right after cloud_save_downloaded on launch. Likely a cloud save written in a newer or different chunk format (or corrupted) that the current serializer rejects, and the assert is fatal. Check the chunk versioning and the cloud save schema, and make the loader tolerate unknown chunks instead of asserting.

Rule: `{"message_contains": "INV2"}`

## 6. vk_pipeline_cache_segv

15 users (6% of affected users), 30 reports.

30 Android SIGSEGV reports (15 users, Adreno GPUs, mostly on app_launch) on the render thread in VkPipelineCache::Compile. Likely a corrupt or driver-incompatible pipeline cache blob read at startup. Check pipeline cache loading and validation, and consider clearing or versioning the cache on driver change.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 7. texture_release_segv

9 users (3% of affected users), 10 reports.

10 SIGSEGV/EXC_BAD_ACCESS reports (9 users) in TextureCache::Release -> MipStreamer::UploadNextMip on the streaming thread, again after texture_quality_reduced or memory_warning. This is the same family as texture_streaming_segv, probably a double free or a release that races with the upload. Fix it together with the streaming group and check the release path.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 6 turns, 17 tool calls, 20.8s, $0.005. Stopped: finished.
