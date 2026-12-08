# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | store_purchase_callback | 110 | 173 |
| 2 | texture_cache_acquire_crash | 59 | 95 |
| 3 | low_ram_oom_kill | 26 | 50 |
| 4 | vk_swapchain_out_of_date | 20 | 34 |
| 5 | save_chunk_assert | 17 | 93 |
| 6 | vk_pipeline_compile_segv | 15 | 30 |
| 7 | texture_cache_release_crash | 9 | 10 |

## 1. store_purchase_callback

110 users (42% of affected users), 173 reports.

173 reports (110 users, both iOS and Android, all app versions) crash on the main thread in StoreScreen::OnPurchaseComplete, reached through PurchaseManager::DispatchResult and the billing callback (StoreKit dispatch on iOS, BillingBridge onResult on Android). Every report has an iap_purchase_started breadcrumb followed by a scene_load, which suggests the purchase result arrives after the store screen was left or reloaded, leaving a stale or null object. Check the lifetime of StoreScreen and the purchase result handler, and whether the callback is guarded when the screen is gone.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_cache_acquire_crash

59 users (22% of affected users), 95 reports.

95 reports (59 users) crash in TextureCache::Acquire through MaterialInstance::Bind and LevelStreamer::ActivateChunk, mostly on the streaming thread (SIGSEGV on Android, EXC_BAD_ACCESS on iOS). They cluster on Canyon_03 chunk_activate (c6, c7, c8) and follow texture_quality_reduced or memory_warning events. The likely cause is a use-after-free or invalid texture reference when texture quality is dropped while chunks are still being activated. Check the texture quality downgrade path and chunk activation ordering.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 3. low_ram_oom_kill

26 users (10% of affected users), 50 reports.

50 iOS reports (26 users) are OS memory-pressure kills on devices with 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12/A13 GPUs). Nearly all follow a memory_warning, most during scene_load Citadel_02, and the stack shows generic per-frame work such as UIRenderer, Physics, and Particles. Check the memory budget on Citadel_02 and whether memory warnings trigger a reduction in asset load on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

34 Android reports (20 users) on render threads abort with VK_ERROR_OUT_OF_DATE_KHR not handled in VkRenderer::RecreateSwapchain. These follow orientation_changed or split-screen window_resized events. The swapchain recreate path needs to handle the out-of-date result by recreating again rather than asserting. Check the rotation and split-screen handling first, on Mali and Pixel devices.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. save_chunk_assert

17 users (6% of affected users), 93 reports.

93 reports (17 users) abort on launch or at the main menu with 'chunk INV2 not recognised (save_serializer.cpp)' via Assert::Fail and SaveSerializer::ReadChunk, right after cloud_save_downloaded. The likely cause is a cloud save written in a newer or different chunk format (INV2) that the 2.4.x serializer does not understand, so it asserts instead of skipping or migrating the chunk. Check the save format version and whether unknown chunks are handled, and check for affected users' cloud saves.

Rule: `{"message_contains": "INV2"}`

## 6. vk_pipeline_compile_segv

15 users (6% of affected users), 30 reports.

30 Android reports (15 users) segfault inside the Adreno vulkan driver during vkCreateGraphicsPipelines, called from VkPipelineCache::Compile on the render thread, mostly right after app_launch. This looks like a pipeline cache or driver bug on Adreno 6xx/7xx GPUs with specific driver versions (V@0502.0). Check the pipeline cache contents loaded at startup and test on those driver builds.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 7. texture_cache_release_crash

9 users (3% of affected users), 10 reports.

10 reports (9 users) crash in TextureCache::Release from MipStreamer::UploadNextMip on the streaming thread, after texture_quality_reduced events. This is the same texture-streaming race as texture_cache_acquire_crash, showing up on the release side. Fix it together with that group and check mip upload against texture release during quality changes.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 7 turns, 19 tool calls, 21.5s, $0.006. Stopped: finished.
