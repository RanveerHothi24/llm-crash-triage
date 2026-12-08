# Crash triage report

500 reports from 326 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_use_after_resume | 105 | 151 |
| 2 | navmesh_recursion_harbour | 54 | 81 |
| 3 | texture_streaming_memory_pressure | 50 | 81 |
| 4 | vulkan_swapchain_out_of_date | 32 | 43 |
| 5 | gamepad_disconnect_poll | 24 | 35 |
| 6 | iap_purchase_callback_crash | 21 | 30 |
| 7 | adreno_pipeline_compile_crash | 13 | 21 |
| 8 | low_ram_ios_oom_citadel | 8 | 17 |
| 9 | save_chunk_inv2_unrecognised | 6 | 26 |

## 1. audio_voice_use_after_resume

105 users (32% of affected users), 151 reports.

Audio-thread segfaults (VoiceBuffer::Read and AudioMixer::MixVoices, 151 reports, about 105 users) that always happen right after app_foreground, following app_background. Likely cause: voice/audio buffers are freed or invalidated on background, or on audio focus loss, and the mixer still reads them after resume. Check the audio teardown and restore path on resume and the audio focus handling, on both Android (Oboe/AAudio) and iOS (AURemoteIO); this affects both platforms and all app versions 2.3.2 to 2.4.1.

Rule: `{"thread": ["audio"], "last_breadcrumb_contains": "app_foreground"}`

## 2. navmesh_recursion_harbour

54 users (17% of affected users), 81 reports.

Stack overflow (guard page hit) on the AI thread in NavMesh::ExpandNode (81 reports, about 54 users), almost all after reaching harbour_02 checkpoints 3 to 5 on Harbour_02. Likely cause: unbounded or cyclic recursion in NavMesh node expansion, with no depth limit or visited set, on a particular harbour navmesh layout. Check the recursion in ExpandNode and the Harbour_02 navmesh data; it is mostly Android (Galaxy A52, A14, Moto G Power) with some iOS.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_streaming_memory_pressure

50 users (15% of affected users), 81 reports.

Segfaults in TextureCache::Acquire and TextureCache::Release on the streaming thread, plus some main thread crashes (81 reports, about 50 users). They follow memory_warning and texture_quality_reduced (high->medium->low) events, and chunk activation on Canyon_03, so the crashes come from texture cache entries being freed or evicted while still in use under memory pressure. Check the texture eviction and quality-downgrade path against in-flight MipStreamer uploads and LevelStreamer chunk activation. Affects both platforms, mostly devices with 4GB or more RAM.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 4. vulkan_swapchain_out_of_date

32 users (10% of affected users), 43 reports.

Fatal assertion 'VK_ERROR_OUT_OF_DATE_KHR not handled' on the render thread in Assert::Fail (43 reports, about 32 users), all on Android with Mali GPUs (Galaxy A14, Pixel 6, Pixel 8, Galaxy S10). It happens after orientation_changed or split-screen window_resized. Likely cause: the swapchain is not recreated when the surface goes out of date on rotation or resize, and the error is asserted instead. Check VkRenderer::Present and RecreateSwapchain for handling of VK_ERROR_OUT_OF_DATE_KHR.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE_KHR"}`

## 5. gamepad_disconnect_poll

24 users (7% of affected users), 35 reports.

Crash on the input thread in GamepadDevice::Poll (35 reports, about 24 users, both platforms). Every report has a controller_disconnected breadcrumb just before the crash, often after a controller_connected earlier in the session. Likely cause: a stale device pointer is still polled after the controller is removed. Check the disconnect handling in InputRouter and GamepadDevice, and make sure the device list is updated before Poll runs.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. iap_purchase_callback_crash

21 users (6% of affected users), 30 reports.

Crash on the main thread in StoreScreen::OnPurchaseComplete via the Android BillingBridge onResult callback (30 reports, about 21 users, both platforms, mostly Android). It follows iap_purchase_started, often when the scene changes during the purchase. Likely cause: the billing result callback dereferences a StoreScreen or PurchaseManager that was destroyed or never set up when the purchase completes. Check object lifetime for the purchase callback and handle results that arrive after the screen closes.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. adreno_pipeline_compile_crash

13 users (4% of affected users), 21 reports.

Segfault in the Adreno Vulkan driver (V@0502.0) inside vkCreateGraphicsPipelines, reached via VkPipelineCache::Compile on the render thread (21 reports, about 13 users, all Android Adreno devices on driver 0502.0). It often happens right after app_launch or in the garage and settings menus. Likely cause: a pipeline cache or shader compile bug that triggers a driver crash on this older Adreno driver build. Check the pipeline cache load and compile path, and consider a workaround or fallback for that driver version.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. low_ram_ios_oom_citadel

8 users (2% of affected users), 17 reports.

iOS OS-level kills (OOM_KILL, 17 reports, 8 users) on devices with 3GB RAM or less (iPhone XR, SE 2nd gen, iPad 9th gen, all A12 or A13 GPUs). These come right after memory_warning, mostly on scene_load Citadel_02, and the stack frames are arbitrary. Likely cause: Citadel_02 exceeds the memory budget on low-RAM devices. Check the memory budget per scene and the response to memory warnings on those devices.

Rule: `{"exception_contains": "OOM"}`

## 9. save_chunk_inv2_unrecognised

6 users (2% of affected users), 26 reports.

Fatal assertion 'chunk INV2 not recognised' in SaveSerializer::ReadChunk on the main thread (26 reports, only 6 users, both platforms). It happens at app_launch or menu_open right after cloud_save_downloaded. Likely cause: a cloud save written by a newer or different build, or a corrupted save, has an INV2 chunk that this version cannot parse, and the loader asserts instead of skipping or migrating it. Check the save format versioning and the cloud-download path. The few affected users may need save recovery.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 25 tool calls, 27.3s, $0.008. Stopped: finished.
