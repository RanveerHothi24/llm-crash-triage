# Crash triage report

499 reports from 285 users, 7 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_oom_citadel | 80 | 168 |
| 2 | voicebuffer_after_background | 63 | 90 |
| 3 | gamepad_disconnect_poll | 34 | 48 |
| 4 | assert_vk_swapchain | 24 | 39 |
| 5 | texture_cache_mip_race | 21 | 33 |
| 6 | store_purchase_callback | 20 | 29 |
| 7 | assert_save_load | 13 | 62 |

## 1. ios_oom_citadel

80 users (28% of affected users), 168 reports.

OS memory-pressure kills on iOS devices with 3GB RAM (iPhone XR, SE 2, iPad 9) around Citadel_02 scene loads, preceded by memory warnings. The stack is arbitrary. Check the Citadel_02 memory footprint, texture and audio bank budgets, and streaming limits on A12/A13 devices.

Rule: `{"exception_contains": "OOM"}`

## 2. voicebuffer_after_background

63 users (22% of affected users), 90 reports.

Audio thread crashes in AudioMixer::MixVoices/VoiceBuffer::Read right after app_foreground on both platforms. Voice buffers are probably freed or invalidated during backgrounding or audio-focus loss while the audio callback is still running. Check the audio lifecycle teardown and resume path.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 3. gamepad_disconnect_poll

34 users (12% of affected users), 48 reports.

Input thread crashes in GamepadDevice::Poll right after controller_disconnected, on both platforms. The device object is probably freed on disconnect while InputRouter still polls it. Check the lifetime handling in InputRouter::Dispatch.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 4. assert_vk_swapchain

24 users (8% of affected users), 39 reports.

Android-only assertion aborts in VkRenderer::RecreateSwapchain/Present after orientation changes or split-screen resizes, on Mali GPUs. Check swapchain recreation with a zero or changed surface extent, and the render thread synchronization.

Rule: `{"top_frame_contains": "Assert::Fail", "frame_contains": "VkRenderer"}`

## 5. texture_cache_mip_race

21 users (7% of affected users), 33 reports.

Crashes on the MipStreamer streaming thread in TextureCache::Acquire/Release right after texture_quality_reduced, mostly on Android. Likely a race or use-after-free between the quality downgrade evicting textures and mip uploads. Check the locking around eviction versus UploadNextMip.

Rule: `{"frame_contains": "MipStreamer"}`

## 6. store_purchase_callback

20 users (7% of affected users), 29 reports.

Main-thread crashes in StoreScreen::OnPurchaseComplete, called from PurchaseManager::DispatchResult on both iOS and Android, after iap_purchase_started. The purchase callback probably arrives after the store screen was destroyed or changed scene. Check the callback lifetime and the null checks.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. assert_save_load

13 users (5% of affected users), 62 reports.

Assertion aborts on the main thread at launch after cloud_save_downloaded (SaveSerializer::ReadChunk), only in 2.4.0 and 2.4.1, from few users who crash repeatedly. Likely a cloud save format or corruption problem that a new-version assert rejects. Check the save schema changes and add graceful handling of bad saves.

Rule: `{"top_frame_contains": "Assert::Fail", "breadcrumb_contains": "cloud_save_downloaded"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 18 tool calls, 20.3s, $0.098. Stopped: finished.
