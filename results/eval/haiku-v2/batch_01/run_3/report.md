# Crash triage report

500 reports from 296 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voice_buffer_audio_fault | 107 | 157 |
| 2 | vulkan_pipeline_compile_segv | 40 | 84 |
| 3 | ios_low_ram_oom_kill | 30 | 58 |
| 4 | store_purchase_callback | 24 | 37 |
| 5 | navmesh_stack_overflow | 22 | 31 |
| 6 | swapchain_out_of_date | 19 | 27 |
| 7 | gamepad_disconnect_poll | 16 | 24 |
| 8 | texture_streaming_low_mem | 13 | 22 |
| 9 | save_chunk_inv2 | 10 | 45 |

## 1. voice_buffer_audio_fault

107 users (36% of affected users), 157 reports.

The audio thread faults in VoiceBuffer::Read and AudioMixer::MixVoices, and every report has app_foreground as its last breadcrumb after an app_background (157 reports, 107 users, both platforms, all app versions). Likely a voice buffer is freed while backgrounded or during audio route or session changes, and the mixer then reads it on resume. This is the largest group, so check the audio session interruption and resume path first.

Rule: `{"thread": ["audio"]}`

## 2. vulkan_pipeline_compile_segv

40 users (14% of affected users), 84 reports.

Android Adreno GPUs segfault inside vkCreateGraphicsPipelines via VkPipelineCache::Compile on the render thread, mostly during app_launch (84 reports, 40 users, Adreno 6xx/7xx, all Android versions). Likely a driver bug or a bad pipeline cache file loaded at startup. Check whether the cache is invalidated across driver versions, and test pipeline creation on the Adreno driver versions listed.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. ios_low_ram_oom_kill

30 users (10% of affected users), 58 reports.

iOS devices with 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12/A13 GPUs) are killed by the OS under memory pressure (58 reports, 30 users). Kills follow memory_warning events, mostly during scene_load Citadel_02, and the top frames (PhysicsWorld, AudioBank, ParticleSystem) are just where the process was when it was killed. Check peak memory on Citadel_02 load and lower the asset budget or streaming for low-RAM devices.

Rule: `{"message_contains": "Process terminated by the OS"}`

## 4. store_purchase_callback

24 users (8% of affected users), 37 reports.

The main thread crashes in StoreScreen::OnPurchaseComplete while dispatching the billing result back through PurchaseManager::DispatchResult after an iap_purchase_started event (37 reports, 24 users, both platforms). Likely a stale store-screen or callback pointer when the purchase completes after the screen was closed or the scene changed. Check the lifetime of the store screen and the billing callback.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. navmesh_stack_overflow

22 users (7% of affected users), 31 reports.

The AI thread overflows its stack in recursive NavMesh::ExpandNode while the player is on Harbour_02 between checkpoints 3 and 5 (31 reports, 22 users, mixed iOS and Android). Likely unbounded or too-deep recursion in the pathfinding expansion. Check the recursion depth limit and convert it to an iterative search or heap-allocated queue.

Rule: `{"message_contains": "Stack guard page"}`

## 6. swapchain_out_of_date

19 users (6% of affected users), 27 reports.

Android render thread asserts because VK_ERROR_OUT_OF_DATE_KHR is not handled during swapchain present or recreate. It follows orientation changes and split-screen window resizes (27 reports, 19 users, all Android, many Mali GPUs). Check VkRenderer::Present and RecreateSwapchain and make sure the out-of-date result triggers a swapchain rebuild instead of an assert.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 7. gamepad_disconnect_poll

16 users (5% of affected users), 24 reports.

The input thread dereferences a gamepad device in GamepadDevice::Poll right after a controller_disconnected event (24 reports, 16 users, both platforms). Likely the device is freed on disconnect while the poll loop still holds a pointer to it. Check the disconnect path and make sure the poll loop drops or checks the device handle.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. texture_streaming_low_mem

13 users (4% of affected users), 22 reports.

The streaming thread faults in TextureCache::Acquire or Release (MipStreamer::UploadNextMip) after memory_warning and texture_quality_reduced events (22 reports, 13 users, both platforms). Likely mip memory is freed or unmapped during quality downgrade while uploads are still in flight. Check the synchronization between texture quality reduction and the streaming upload queue.

Rule: `{"top_frame_contains": "TextureCache"}`

## 9. save_chunk_inv2

10 users (3% of affected users), 45 reports.

Save serializer asserts with 'chunk INV2 not recognised' while loading a downloaded cloud save on the main thread right after menu open, so it hits every platform and version (SIGABRT, 45 reports, 10 users). Likely a save format or version mismatch: a cloud save written by a newer build or a different format is read by an older parser. Check the save version header and the cloud_save_downloaded path first.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 27 tool calls, 30.0s, $0.008. Stopped: finished.
