# Crash triage report

499 reports from 285 users, 7 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_oom_low_ram | 80 | 168 |
| 2 | voicebuffer_read_after_resume | 63 | 90 |
| 3 | gamepad_poll_after_disconnect | 34 | 48 |
| 4 | assert_vk_swapchain | 24 | 39 |
| 5 | texture_mip_streaming_segv | 21 | 33 |
| 6 | store_purchase_complete_crash | 20 | 29 |
| 7 | assert_save_cloud_read | 13 | 62 |

## 1. ios_oom_low_ram

80 users (28% of affected users), 168 reports.

iOS OS memory-pressure kills on 3GB devices (iPhone XR, SE 2, iPad 9) mostly around Citadel_02 scene load, after memory warnings. The stack is arbitrary. Check Citadel_02 memory footprint and texture/audio bank budgets on A12/A13 devices.

Rule: `{"exception_contains": "OOM"}`

## 2. voicebuffer_read_after_resume

63 users (22% of affected users), 90 reports.

Audio render thread segfaults in VoiceBuffer::Read / AudioMixer::MixVoices right after app_background then app_foreground (audio focus loss). Likely voice buffers are freed or reset on suspend while the mixer still runs. Check lifecycle teardown/restart of the audio engine.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 3. gamepad_poll_after_disconnect

34 users (12% of affected users), 48 reports.

Input thread crashes in GamepadDevice::Poll right after controller_disconnected. Device object is probably destroyed while InputRouter still polls it. Check device lifetime and locking on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 4. assert_vk_swapchain

24 users (8% of affected users), 39 reports.

Android-only Vulkan assertions in VkRenderer::RecreateSwapchain/Present after orientation change or split-screen resize. Mostly 2.4.x. Check swapchain recreation handling of surface size/extent changes.

Rule: `{"top_frame_contains": "Assert::Fail", "frame_contains": "VkRenderer"}`

## 5. texture_mip_streaming_segv

21 users (7% of affected users), 33 reports.

Streaming-thread crash in TextureCache Acquire/Release via MipStreamer::UploadNextMip right after a texture_quality_reduced event following a memory warning. Likely a race between quality downgrade freeing textures and mip uploads. Affects both platforms, mainly Android.

Rule: `{"frame_contains": "MipStreamer", "none_of": [{"exception_contains": "OOM"}]}`

## 6. store_purchase_complete_crash

20 users (7% of affected users), 29 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult (BillingBridge on Android) after iap_purchase_started. The callback likely touches a store screen that has been closed or destroyed. Mostly 2.4.x.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. assert_save_cloud_read

13 users (5% of affected users), 62 reports.

Assertion on main thread at launch (SaveSerializer::ReadChunk) after cloud_save_downloaded, in 2.4.0/2.4.1 only. A new save format or a corrupt cloud save is likely. It comes from few users (about 13) who crash repeatedly, so check those saves and the serializer change.

Rule: `{"top_frame_contains": "Assert::Fail", "breadcrumb_contains": "cloud_save_downloaded"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 21 tool calls, 21.2s, $0.119. Stopped: finished.
