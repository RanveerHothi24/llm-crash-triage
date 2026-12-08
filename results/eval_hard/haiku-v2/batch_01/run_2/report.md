# Crash triage report

499 reports from 285 users, 7 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_oom_citadel_low_ram | 80 | 168 |
| 2 | audio_mixer_resume_crash | 63 | 90 |
| 3 | gamepad_poll_disconnect | 34 | 48 |
| 4 | assert_swapchain_vkrenderer | 24 | 39 |
| 5 | texture_stream_mip_crash | 21 | 33 |
| 6 | store_purchase_callback_crash | 20 | 29 |
| 7 | assert_cloud_save_menu | 13 | 62 |

## 1. ios_oom_citadel_low_ram

80 users (28% of affected users), 168 reports.

iOS processes are killed by the OS under memory pressure (OOM_KILL) on low-RAM devices (iPhone XR, iPhone SE 2nd gen, iPad 9th gen; A12/A13 GPUs, 3GB RAM), mostly right after loading Citadel_02 and after a memory_warning. The crash frame (UIRenderer, TextureCache, ParticleSystem, LevelStreamer) only shows where allocation happened. Check Citadel_02 peak memory (textures, particles, level streaming) and whether memory_warning handling sheds enough load, and test on 3GB devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 2. audio_mixer_resume_crash

63 users (22% of affected users), 90 reports.

Audio mixer reads a voice buffer that has been freed or invalidated, faulting in VoiceBuffer::Read / AudioMixer::MixVoices (oboe callback on Android, AURemoteIO on iOS). Almost every report has app_background then app_foreground as the last events, and many show audio_focus_lost or audio_interruption, so the bug is probably in resume or audio-session teardown. Affects both platforms across app versions 2.3.2 to 2.4.1. Check voice buffer lifetime across background/foreground and audio focus changes.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer"}, {"top_frame_contains": "AudioMixer"}]}`

## 3. gamepad_poll_disconnect

34 users (12% of affected users), 48 reports.

Input polling dereferences a stale gamepad device pointer after a controller disconnects (GamepadDevice::Poll in InputRouter::Dispatch on the input thread). Every report's last breadcrumb is controller_disconnected, and it hits both iOS (EXC_BAD_ACCESS) and Android (SIGSEGV). Check that the device is removed from the poll list, and null-checked, on disconnect, including on the input thread.

Rule: `{"top_frame_contains": "GamepadDevice"}`

## 4. assert_swapchain_vkrenderer

24 users (8% of affected users), 39 reports.

Android Vulkan renderer asserts during swapchain recreation or present (Assert::Fail in VkRenderer::RecreateSwapchain / Present), abort via SIGABRT. Triggered after orientation_changed or window_resized to split-screen, on Mali and Adreno GPUs. Check swapchain recreation on resize/rotation and the surface-size assumptions the assert makes.

Rule: `{"message_contains": "Assertion failed", "frame_contains": "VkRenderer"}`

## 5. texture_stream_mip_crash

21 users (7% of affected users), 33 reports.

The texture streaming thread touches a freed or unmapped mip (TextureCache::Acquire / Release via MipStreamer::UploadNextMip) after texture quality was dropped under memory pressure. Almost all Android (Galaxy A14, Pixel 6, Mali GPUs) with last breadcrumb texture_quality_reduced. Check the race between quality downgrade and in-flight mip uploads, and cache eviction ordering.

Rule: `{"top_frame_contains": "TextureCache"}`

## 6. store_purchase_callback_crash

20 users (7% of affected users), 29 reports.

The purchase-complete callback dereferences a bad pointer in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult and the Android BillingBridge onResult. Always after iap_purchase_started, on both platforms, with a mix of scene loads. Check object lifetime of the store screen across async billing results (screen closed or reloaded before the callback returns).

Rule: `{"top_frame_contains": "StoreScreen"}`

## 7. assert_cloud_save_menu

13 users (5% of affected users), 62 reports.

Assertion fails in SaveSerializer::ReadChunk (SIGABRT) right after cloud_save_downloaded at launch, with the crash surfacing in the main menu. Affects Android (Redmi Note 10, Galaxy A14, Moto G) and iOS, app versions 2.4.0 and 2.4.1. Check how the cloud save chunk is validated and whether a partial or newer-format download trips the assert.

Rule: `{"message_contains": "Assertion failed", "breadcrumb_contains": "cloud_save_downloaded"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 9 turns, 29 tool calls, 33.3s, $0.009. Stopped: finished.
