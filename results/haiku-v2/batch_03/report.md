# Crash triage report

500 reports from 326 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voice_buffer_read | 105 | 151 |
| 2 | navmesh_expand_stack_overflow | 54 | 81 |
| 3 | texture_cache_memory_pressure | 48 | 79 |
| 4 | vk_swapchain_out_of_date | 32 | 43 |
| 5 | gamepad_poll_disconnect | 24 | 35 |
| 6 | store_purchase_callback | 21 | 30 |
| 7 | vk_pipeline_compile_adreno | 13 | 21 |
| 8 | oom_kill_low_ram_ios | 8 | 19 |
| 9 | save_chunk_inv2_unrecognised | 6 | 26 |

## 1. voice_buffer_read

105 users (32% of affected users), 151 reports.

Audio thread crashes (SIGSEGV/EXC_BAD_ACCESS) in VoiceBuffer::Read and AudioMixer::MixVoices, almost always right after app_background then app_foreground, often with audio_focus_lost before it. Affects both Android and iOS across all app versions, the largest group (151 reports, about 105 users). Check whether voice buffers are freed or invalidated on background/audio-focus loss while the mixer is still reading them, and whether the audio stream is restarted without resetting voice state.

Rule: `{"thread": ["audio"]}`

## 2. navmesh_expand_stack_overflow

54 users (17% of affected users), 81 reports.

NavMesh::ExpandNode recurses until the AI thread's stack guard page is hit (Stack guard page hit / stack overflow), happening on Harbour_02 right after checkpoints cp3 to cp5. Mostly Android (Galaxy A52/A14, Moto G Power) and some iOS 18.5 and iPhone 15, across 2.3.2 to 2.4.1. Check for unbounded recursion in node expansion on this level's navmesh, and whether the recursion depth or stack size differs on these devices.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_cache_memory_pressure

48 users (15% of affected users), 79 reports.

Texture streaming thread (MipStreamer::UploadNextMip via TextureCache::Acquire/Release) crashes after memory_warning and texture quality being stepped down (high->medium->low), often on Canyon_03 chunk activations. Affects 2.4.0 most, on both platforms and devices with 4 GB+ RAM. Check for mip uploads or cache entries that are still referenced after eviction during memory pressure, and whether the quality downgrade path frees textures that streaming still uses.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 4. vk_swapchain_out_of_date

32 users (10% of affected users), 43 reports.

Android render thread aborts with SIGABRT because Assert::Fail fires on VK_ERROR_OUT_OF_DATE_KHR during Present or RecreateSwapchain, right after orientation_changed or split-screen window_resized. Concentrated on Mali-G52 and Galaxy A14/Pixel 6/Pixel 8 devices. Check that out-of-date swapchain results trigger a swapchain recreate instead of an assert, especially on rotation and split-screen.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. gamepad_poll_disconnect

24 users (7% of affected users), 35 reports.

Input thread crashes in GamepadDevice::Poll, always right after controller_disconnected, on both platforms and across versions including 2.3.2. Check that the device handle is cleared or guarded when a controller disconnects while the poll loop is still running.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. store_purchase_callback

21 users (6% of affected users), 30 reports.

Main thread crashes in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult, after an iap_purchase_started breadcrumb, across iOS and Android. Check whether the purchase result is delivered to the store screen after it has been closed or destroyed, leaving a null or freed pointer, and whether the callback is guarded against that.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. vk_pipeline_compile_adreno

13 users (4% of affected users), 21 reports.

Android render thread SIGSEGVs inside the Adreno vkCreateGraphicsPipelines driver call (driver V@0502.0) during VkPipelineCache::Compile, mostly at app_launch or when opening the garage or settings menus. Affects Adreno 6xx/7xx devices on Android 12 to 16. Check the pipeline cache compile path against this driver version and consider a driver-specific workaround or a cache-invalidation rule.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. oom_kill_low_ram_ios

8 users (2% of affected users), 19 reports.

iOS devices with 3 GB RAM (iPhone XR, iPhone SE 2nd gen, a few others) are killed by the OS under memory pressure, usually right after a memory_warning or on loading Citadel_02. The stack shows wherever the code was, so the stack is not a useful clue. Check peak memory on Citadel_02 for low-RAM devices and whether memory_warning handling frees enough.

Rule: `{"message_contains": "Process terminated by the OS under memory pressure"}`

## 9. save_chunk_inv2_unrecognised

6 users (2% of affected users), 26 reports.

Main thread asserts on launch or menu open after cloud_save_downloaded, with 'chunk INV2 not recognised' in save_serializer.cpp. Small set of users (about 6) on Galaxy S22, iPad and iPhone 13 across 2.4.0 and 2.4.1. Check which build writes INV2 chunks and whether cloud saves from another build or device are read by an older parser, and whether the reader should skip unknown chunks instead of asserting.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 27 tool calls, 32.7s, $0.009. Stopped: finished.
