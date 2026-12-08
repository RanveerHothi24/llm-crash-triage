# Crash triage report

499 reports from 285 users, 7 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_oom_low_ram | 80 | 168 |
| 2 | voicebuffer_after_background | 63 | 90 |
| 3 | gamepad_disconnect_race | 34 | 48 |
| 4 | vk_swapchain_assert | 24 | 39 |
| 5 | texture_cache_mip_streaming | 21 | 33 |
| 6 | store_purchase_callback | 20 | 29 |
| 7 | save_serializer_assert | 13 | 62 |

## 1. ios_oom_low_ram

80 users (28% of affected users), 168 reports.

OS memory-pressure kills on 3GB iOS devices (iPhone XR, SE 2, iPad 9) mostly after loading Citadel_02 and following memory warnings. Stack is arbitrary. Check Citadel_02 memory footprint and the low-RAM budgets.

Rule: `{"exception_contains": "OOM"}`

## 2. voicebuffer_after_background

63 users (22% of affected users), 90 reports.

Crashes in VoiceBuffer::Read/AudioMixer::MixVoices on the audio thread right after app_foreground, on both platforms. Voice buffers are probably released on background and the mixer reads them on resume. Check the audio lifecycle on foreground.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 3. gamepad_disconnect_race

34 users (12% of affected users), 48 reports.

Input thread crashes in GamepadDevice::Poll after controller_disconnected on both platforms. Device is likely freed while InputThread still polls it. Check device lifetime on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 4. vk_swapchain_assert

24 users (8% of affected users), 39 reports.

Android Vulkan assert in VkRenderer::RecreateSwapchain/Present after orientation change or split-screen resize. Check swapchain recreation and surface extent handling.

Rule: `{"top_frame_contains": "Assert::Fail", "frame_contains": "VkRenderer"}`

## 5. texture_cache_mip_streaming

21 users (7% of affected users), 33 reports.

Segfaults in TextureCache::Acquire/Release on the mip streaming thread right after texture_quality_reduced events under memory warnings. Likely a texture freed while the streamer uploads mips. Check synchronization between quality downgrade and MipStreamer.

Rule: `{"frame_contains": "MipStreamer::UploadNextMip", "exception_contains": "S"}`

## 6. store_purchase_callback

20 users (7% of affected users), 29 reports.

Main-thread crashes in StoreScreen::OnPurchaseComplete when the billing or StoreKit result is delivered after iap_purchase_started. Probably a stale or destroyed screen pointer. Check the callback lifetime across scene changes.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. save_serializer_assert

13 users (5% of affected users), 62 reports.

Assertion abort in SaveSerializer::ReadChunk on the main thread at launch after cloud_save_downloaded, in 2.4.0 and 2.4.1 only. Likely a cloud save format or validation regression. Check the save schema change and the assert condition.

Rule: `{"top_frame_contains": "Assert::Fail", "frame_contains": "SaveSerializer"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 18 tool calls, 19.5s, $0.081. Stopped: finished.
