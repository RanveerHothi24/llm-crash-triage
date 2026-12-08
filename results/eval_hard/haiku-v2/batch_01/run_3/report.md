# Crash triage report

499 reports from 285 users, 8 groups, 24 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_memory_kill_citadel | 80 | 168 |
| 2 | voice_buffer_use_after_free | 63 | 90 |
| 3 | gamepad_disconnect_poll | 34 | 48 |
| 4 | android_swapchain_assert | 24 | 39 |
| 5 | texture_stream_fault | 21 | 33 |
| 6 | purchase_complete_crash | 20 | 29 |
| 7 | cloud_save_assert | 13 | 62 |
| 8 | haptics_play_segv | 6 | 6 |

## 1. ios_memory_kill_citadel

80 users (28% of affected users), 168 reports.

iOS jetsam kills (OOM_KILL, 'terminated by the OS under memory pressure') on 3-4GB devices (iPhone XR, iPhone SE 2nd gen, iPad 9th gen; A12/A13 GPUs), almost always during scene_load Citadel_02 after memory_warning. The crash frame (DrawBatch, TextureCache, ParticleSystem, LevelStreamer) is just where allocation happened, so the cause is the Citadel_02 memory budget on low-RAM devices. Check peak memory in Citadel_02 and whether the memory-warning handler sheds enough (particles, texture, audio banks) before load.

Rule: `{"exception_contains": "OOM_KILL"}`

## 2. voice_buffer_use_after_free

63 users (22% of affected users), 90 reports.

Bad memory access in the audio mixer (VoiceBuffer::Read, AudioMixer::MixVoices), on both Android (SIGSEGV) and iOS (EXC_BAD_ACCESS). Every crash happens right after app_background then app_foreground, often after audio_focus_lost or audio_interruption. Likely voice buffers freed or invalidated during audio interruption or route change and then read on resume. Check the audio session interruption and resume path, and buffer lifetime across it.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}], "none_of": [{"exception_contains": "OOM"}, {"exception_contains": "SIGABRT"}]}`

## 3. gamepad_disconnect_poll

34 users (12% of affected users), 48 reports.

Bad access in GamepadDevice::Poll (InputRouter::Dispatch on the input thread), on iOS (EXC_BAD_ACCESS) and Android (SIGSEGV). Every crash comes right after controller_disconnected, so the poll reads a device object that was freed on disconnect. Check controller disconnect teardown versus the polling thread, and add a null/liveness check.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 4. android_swapchain_assert

24 users (8% of affected users), 39 reports.

Android-only SIGABRT from Assert::Fail inside VkRenderer::RecreateSwapchain / VkRenderer::Present, right after orientation_changed or window_resized to split_screen. Affects Mali and Adreno devices across Android 12-16, mostly on 2.4.x. Check swapchain recreation on orientation change and split-screen resize, and what the assertion condition is (e.g. zero-size surface).

Rule: `{"message_contains": "Assertion", "frame_contains": "VkRenderer"}`

## 5. texture_stream_fault

21 users (7% of affected users), 33 reports.

Crash in the texture streaming thread (MipStreamer::UploadNextMip, TextureCache::Acquire/Release), mostly Android SIGSEGV and some iOS EXC_BAD_ACCESS. Almost always after memory_warning and texture_quality_reduced (high->medium->low), so cache eviction races with mip uploads under memory pressure. Affects low-to-mid RAM devices such as Galaxy A14, Pixel 6 and Mali-G52 devices. Check the eviction and release path against in-flight streaming uploads.

Rule: `{"frame_contains": "MipStreamer::UploadNextMip"}`

## 6. purchase_complete_crash

20 users (7% of affected users), 29 reports.

Bad access in StoreScreen::OnPurchaseComplete, reached through PurchaseManager::DispatchResult (on Android via the BillingBridge JNI callback). It happens after iap_purchase_started, when the purchase result comes back after the player has moved scene (Harbour, Tutorial, Canyon). Check whether the store screen or purchase manager is destroyed before the billing callback returns, and guard the callback.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. cloud_save_assert

13 users (5% of affected users), 62 reports.

SIGABRT / EXC_CRASH from Assert::Fail in the save-data path, occurring at menu_open: main right after cloud_save_downloaded at app launch. Affects both iOS (about 27) and Android (about 35), mostly on 2.4.0 and 2.4.1 and on low-RAM Android devices (Redmi Note 10, Galaxy A14, Moto G Power). Check the cloud save deserializer (SaveSerializer::ReadChunk) for version-mismatch or corrupt-chunk assertions when downloaded data is merged.

Rule: `{"message_contains": "Assertion"}`

## 8. haptics_play_segv

6 users (2% of affected users), 6 reports.

Small Android-only group: SIGSEGV in HapticsDriver::Play on the main thread, on low-end devices (Galaxy A14, Moto G Power, Mali-G52). Few reports. Check the haptics handle lifetime and whether a null driver is used when the device has no vibration motor or the handle is closed.

Rule: `{"top_frame_contains": "HapticsDriver"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 9 turns, 30 tool calls, 37.4s, $0.011. Stopped: finished.
