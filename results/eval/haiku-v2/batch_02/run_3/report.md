# Crash triage report

500 reports from 265 users, 7 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | purchase_dispatch_crash | 110 | 173 |
| 2 | texture_mip_upload_streaming | 43 | 64 |
| 3 | oom_kill_low_ram_ios | 26 | 50 |
| 4 | swapchain_out_of_date_android | 20 | 34 |
| 5 | texture_chunk_activate_crash | 19 | 41 |
| 6 | save_chunk_inv2_assert | 17 | 93 |
| 7 | adreno_pipeline_compile_crash | 15 | 30 |

## 1. purchase_dispatch_crash

110 users (42% of affected users), 173 reports.

173 reports (about 110 users, both platforms, all app versions) crash on the main thread in StoreScreen::OnPurchaseComplete -> PurchaseManager::DispatchResult, with SIGSEGV or EXC_BAD_ACCESS. Every report has iap_purchase_started right before the crash, usually after a scene load. Likely a purchase callback that touches a store screen or object that has already been destroyed or is null. Check the lifetime of StoreScreen when the billing result arrives (Android BillingBridge onResult, iOS dispatch main queue) and whether the screen can be closed while a purchase is pending.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 2. texture_mip_upload_streaming

43 users (16% of affected users), 64 reports.

64 streaming-thread reports (about 43 users, both platforms, all versions) crash in MipStreamer::UploadNextMip, reached through TextureCache::Acquire or TextureCache::Release. Every one follows a memory_warning and a texture_quality_reduced step (high->medium or medium->low). Likely a race where the quality downgrade frees or evicts textures while the streaming thread is still uploading mips for them. Check synchronisation between texture_quality_reduced and the mip upload queue, and which thread owns texture release.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. oom_kill_low_ram_ios

26 users (10% of affected users), 50 reports.

50 iOS reports (about 26 users; iPhone XR, iPhone SE 2nd gen, iPad 9th gen; all 3GB RAM or less) were killed by the OS under memory pressure. Nearly all follow a memory_warning, most while in scene_load Citadel_02, and the top frames are spread across render, physics, texture and audio code. Kills by the OS land wherever the code was. Check peak memory on Citadel_02 for 3GB devices, and whether the game responds to memory warnings quickly enough.

Rule: `{"exception_contains": "OOM"}`

## 4. swapchain_out_of_date_android

20 users (8% of affected users), 34 reports.

34 Android reports (about 20 users, mostly Pixel 8, Galaxy S10 and Mali GPUs, all app versions) abort on the render thread with "VK_ERROR_OUT_OF_DATE_KHR not handled" in VkRenderer::RecreateSwapchain. They follow orientation_changed or a split-screen window_resized. Likely the swapchain recreation path does not handle VK_ERROR_OUT_OF_DATE_KHR and asserts instead of recreating again. Check the handling of the out-of-date result on rotation and split-screen.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. texture_chunk_activate_crash

19 users (7% of affected users), 41 reports.

41 main-thread reports (about 19 users, 2.4.0 only, iOS and Android) crash in TextureCache::Acquire -> MaterialInstance::Bind -> LevelStreamer::ActivateChunk while Canyon_03 chunks c6, c7 or c8 are activating. Likely a texture referenced by a chunk being activated is missing or already released, so it is a race or a missing load in the chunk activation path. Check the chunk texture list for canyon_03_c6 to c8 and what is evicted when a chunk activates; 2.4.0 looks like the affected version.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "thread": ["main"], "breadcrumb_contains": "chunk_activate"}`

## 6. save_chunk_inv2_assert

17 users (6% of affected users), 93 reports.

93 reports (about 17 users, mostly Android plus some iOS, app 2.4.0 and 2.4.1) abort with the assertion "chunk 'INV2' not recognised (save_serializer.cpp)" in SaveSerializer::ReadChunk. Every report follows cloud_save_downloaded and then menu_open on the main menu, so the crash happens on launch when a cloud save is loaded. Likely a save written by a newer or different build that uses an INV2 chunk the 2.4.x reader does not know, or a corrupted download. Check what writes INV2 and add forward-compatible handling or validation for unknown chunks.

Rule: `{"message_contains": "INV2"}`

## 7. adreno_pipeline_compile_crash

15 users (6% of affected users), 30 reports.

30 Android reports (about 15 users, Adreno 610, 612, 618, 660 and 730 all on driver V@0502.0, across app versions) segfault on the render thread inside vulkan.adreno.so vkCreateGraphicsPipelines via VkPipelineCache::Compile. Most happen right after app_launch. Likely an Adreno driver bug in pipeline creation triggered by the pipeline cache or a specific shader. Check the pipeline cache contents and a workaround for this driver version, and confirm with the GPU driver list.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 20 tool calls, 24.2s, $0.007. Stopped: finished.
