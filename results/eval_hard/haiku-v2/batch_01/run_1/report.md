# Crash triage report

499 reports from 285 users, 9 groups, 0 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_oom_citadel | 80 | 168 |
| 2 | voice_buffer_resume_segv | 63 | 90 |
| 3 | gamepad_disconnect_poll | 34 | 48 |
| 4 | swapchain_orientation_assert | 24 | 39 |
| 5 | main_thread_scattered_deref | 24 | 24 |
| 6 | texture_mip_stream_segv | 21 | 33 |
| 7 | purchase_result_callback_segv | 20 | 29 |
| 8 | cloud_save_read_assert | 13 | 62 |
| 9 | haptics_play_segv | 6 | 6 |

## 1. ios_oom_citadel

80 users (28% of affected users), 168 reports.

168 iOS reports (about 80 users) are OS memory kills (OOM_KILL, 'terminated under memory pressure') on 3 GB-class devices (iPhone XR, iPhone SE 2nd gen, iPad 9th gen; A12/A13 GPUs), on app 2.3.2 to 2.4.1. Nearly all happen during scene_load Citadel_02 after memory_warning, so the stack top (UIRenderer, TextureCache, ParticleSystem) is only where allocation happened to be. Check Citadel_02 peak memory (textures, particles, audio bank loads) and whether the budget for low-RAM iOS devices is too high.

Rule: `{"exception_contains": "OOM_KILL"}`

## 2. voice_buffer_resume_segv

63 users (22% of affected users), 90 reports.

90 reports (about 63 users, Android and iOS, all app versions) are invalid-address crashes in the audio mixer (VoiceBuffer::Read, AudioMixer::MixVoices via oboe/AURemoteIO). Every one follows app_background then app_foreground, often after audio_focus_lost. Likely a voice or buffer freed or invalidated on background/resume and then read by the mixer thread. Check the audio focus and resume path and whether voices are torn down on background while the mixer keeps running.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 3. gamepad_disconnect_poll

34 users (12% of affected users), 48 reports.

48 reports (about 34 users, both platforms) crash in GamepadDevice::Poll on the input thread, with the last breadcrumb always controller_disconnected. The likely cause is that the device handle or pointer is still polled after the controller disconnects. Check that device objects are removed or nulled on disconnect, and that polling is synchronized with the disconnect callback.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 4. swapchain_orientation_assert

24 users (8% of affected users), 39 reports.

39 Android reports (about 24 users) are SIGABRT from assertions in VkRenderer::RecreateSwapchain and VkRenderer::Present. They follow orientation_changed or window_resized: split_screen, on Mali and Adreno GPUs across many Android versions. Likely a swapchain not recreated correctly after rotation or split-screen resize, with an assert firing on a stale extent or surface. Check the resize and rotation handling in the Vulkan renderer.

Rule: `{"top_frame_contains": "Assert::Fail"}`

## 5. main_thread_scattered_deref

24 users (8% of affected users), 24 reports.

24 main-thread SEGV or EXC_BAD_ACCESS reports (about 24 users, both platforms) crash in unrelated code: Localization::Lookup, FontAtlas::Glyph, AdBridge::OnClosed, PhotoMode::Capture, ReplayRecorder::Flush, Telemetry::Enqueue and others. They share no frame, and the scattered breadcrumbs suggest a stale-object pattern after menu or ad transitions. Treat as a catch-all: pull the individual reports, and split them once a shared cause appears.

Rule: `{"thread": ["main"], "any_of": [{"exception_contains": "SEGV"}, {"exception_contains": "EXC_BAD_ACCESS"}]}`

## 6. texture_mip_stream_segv

21 users (7% of affected users), 33 reports.

33 reports (about 21 users, mostly Android Mali and Adreno devices) are invalid accesses in TextureCache::Acquire and TextureCache::Release via MipStreamer::UploadNextMip on the streaming thread. Nearly all follow memory_warning and texture_quality_reduced (high to medium, or medium to low). The likely cause is a mip upload racing with texture eviction or downgrade under memory pressure. Check the synchronization between the streaming thread and the quality-reduction path.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 7. purchase_result_callback_segv

20 users (7% of affected users), 29 reports.

29 reports (about 20 users, both platforms) crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult and the Android BillingBridge onResult callback. They follow iap_purchase_started, mostly from Harbour and Citadel scenes. Likely the purchase result arrives after the store screen or its objects are released, so the callback dereferences a dead pointer. Check the lifetime of the store screen and purchase callbacks, and whether results are delivered on the main thread after the screen closes.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 8. cloud_save_read_assert

13 users (5% of affected users), 62 reports.

62 reports (13 users, mostly Android plus some iOS) are SIGABRT from a failed assertion in Assert::Fail via SaveSerializer::ReadChunk. Each one occurs at launch right after cloud_save_downloaded, at menu_open: main, so the trigger is the cloud save payload. Check for a corrupt or version-mismatched save chunk from cloud sync, and whether the reader asserts instead of handling bad data. Few users are affected but each one is probably stuck in a crash loop.

Rule: `{"top_frame_contains": "Assert::Fail", "breadcrumb_contains": "cloud_save_downloaded"}`

## 9. haptics_play_segv

6 users (2% of affected users), 6 reports.

6 Android reports (6 users) are SIGSEGV in HapticsDriver::Play on the main thread, mostly from settings or photo mode. The sample is small, so the cause is unclear. Check the haptics driver's handle lifetime and its initialization on low-RAM Android devices.

Rule: `{"top_frame_contains": "HapticsDriver::Play"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 27 tool calls, 35.1s, $0.011. Stopped: finished.
