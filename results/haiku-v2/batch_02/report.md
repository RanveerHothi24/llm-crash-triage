# Crash triage report

500 reports from 265 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | iap_purchase_crash | 110 | 173 |
| 2 | texture_streaming_acquire | 62 | 105 |
| 3 | oom_kill_low_ram_ios | 26 | 50 |
| 4 | vk_swapchain_out_of_date | 20 | 34 |
| 5 | save_chunk_inv2 | 17 | 93 |
| 6 | adreno_pipeline_compile | 15 | 30 |

## 1. iap_purchase_crash

110 users (42% of affected users), 173 reports.

SIGSEGV/EXC_BAD_ACCESS on the main thread in StoreScreen::OnPurchaseComplete -> PurchaseManager::DispatchResult, right after iap_purchase_started (gem packs, starter bundle, season pass), on 2.3.2 through 2.4.1 on both platforms. Likely the purchase result callback touches a store screen or purchase object that is gone or stale when the billing result arrives after a scene change. Check the object lifetime in DispatchResult and whether the callback is posted to the main queue after the screen is destroyed; test by backgrounding or changing scene during a purchase.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_streaming_acquire

62 users (23% of affected users), 105 reports.

SIGSEGV/EXC_BAD_ACCESS on the streaming thread (and some main thread) in TextureCache::Acquire / TextureCache::Release via MipStreamer::UploadNextMip and LevelStreamer::ActivateChunk. It follows texture_quality_reduced (high->medium->low) and chunk_activate events in Canyon_03, often after memory_warning. Likely a race where the streamer uploads a mip for a texture that was released or re-quantized during the quality drop. Check the locking between quality change and the upload queue, and whether Release frees textures still queued for upload. Affects about 60 users, mostly on 2.4.0, across iOS and Android.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 3. oom_kill_low_ram_ios

26 users (10% of affected users), 50 reports.

iOS-only OS kills (OOM_KILL, 'terminated under memory pressure') on devices with 3 GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen), preceded by memory_warning and usually during scene_load Citadel_02. The stack top varies, so this is memory footprint rather than a code bug at one site. Check peak memory on Citadel_02 and respond to memory_warning by releasing caches and lowering texture or audio budgets on low-RAM devices.

Rule: `{"exception_contains": "OOM"}`

## 4. vk_swapchain_out_of_date

20 users (8% of affected users), 34 reports.

Android-only SIGABRT on the render thread when Vulkan returns VK_ERROR_OUT_OF_DATE_KHR (-1000001004), which is not handled in VkRenderer::RecreateSwapchain / Present. Triggered by orientation_changed or split-screen window resize, on mostly Mali GPUs across Android 12-16. Check the swapchain recreate path and make OUT_OF_DATE a recreate-and-retry rather than an assert.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. save_chunk_inv2

17 users (6% of affected users), 93 reports.

Abort via Assert::Fail in SaveSerializer::ReadChunk with "chunk 'INV2' not recognised" on menu open right after cloud_save_downloaded, on app 2.4.0 and 2.4.1 on both iOS and Android (about 17 users). The cloud save likely contains a newer or different chunk format that the serializer doesn't know, so every launch that pulls that save crashes. Check what writes INV2 and whether the save version is gated; a fix may need a safe skip for unknown chunks and a way to recover the user's save.

Rule: `{"message_contains": "INV2"}`

## 6. adreno_pipeline_compile

15 users (6% of affected users), 30 reports.

Android SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) called from VkPipelineCache::Compile on the render thread, mostly at app_launch or in the garage menu. Affects Adreno 6xx/7xx devices with driver V@0502.0, across 2.3.2 to 2.4.1. Check the pipeline cache contents or whether a stale or corrupt cache from an older build is being fed to the driver, and test on Adreno 730 and 618 with a cleared cache.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 6 turns, 16 tool calls, 24.2s, $0.006. Stopped: finished.
