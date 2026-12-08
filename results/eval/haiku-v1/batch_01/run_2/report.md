# Crash triage report

500 reports from 296 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voice_buffer_read | 86 | 105 |
| 2 | audio_mixer_mix_voices | 45 | 52 |
| 3 | vk_pipeline_cache_compile | 40 | 84 |
| 4 | oom_memory_pressure | 30 | 58 |
| 5 | store_purchase_complete | 24 | 37 |
| 6 | navmesh_expand_overflow | 22 | 31 |
| 7 | vk_swapchain_out_of_date | 19 | 27 |
| 8 | gamepad_poll_controller | 16 | 24 |
| 9 | texture_streaming_low_mem | 13 | 22 |
| 10 | save_chunk_inv2 | 10 | 45 |

## 1. voice_buffer_read

86 users (29% of affected users), 105 reports.

VoiceBuffer::Read on the audio thread dereferences an invalid pointer (SIGSEGV/EXC_BAD_ACCESS), almost always right after app_background then app_foreground. Affects both platforms across 2.3.2 to 2.4.1 and about 86 users. Check voice buffer lifetime across backgrounding and audio session teardown/restart.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. audio_mixer_mix_voices

45 users (15% of affected users), 52 reports.

AudioMixer::MixVoices faults on the audio callback thread (oboe on Android, AURemoteIO on iOS) after app background and foreground, sometimes with audio_route_changed or audio_interruption_began. Likely mixer voice state not reset when the audio session is interrupted or restarted. Check audio interruption and route-change handling in the mixer; it overlaps conceptually with voice_buffer_read and is worth checking together.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 3. vk_pipeline_cache_compile

40 users (14% of affected users), 84 reports.

Android-only SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) reached through VkPipelineCache::Compile on the render thread, mostly right after app_launch. Affects Adreno 6xx/7xx and 610/612 devices (Moto G Power, Galaxy S22/A52, Redmi Note 10) on Android 12 to 16. Check pipeline cache loading and driver-version-specific shader compilation.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. oom_memory_pressure

30 users (10% of affected users), 58 reports.

iOS devices with 3 GB RAM or less (iPhone XR, SE 2nd gen, iPad 9th gen, A12/A13 GPUs) are killed by the OS under memory pressure. Most happen during scene_load Citadel_02 after memory_warning, in PhysicsWorld, AudioBank, ParticleSystem and TextureCache. Check asset budgets and memory warning handling for Citadel_02 on low-RAM devices.

Rule: `{"exception_contains": "OOM"}`

## 5. store_purchase_complete

24 users (8% of affected users), 37 reports.

StoreScreen::OnPurchaseComplete crashes on the main thread in the billing result dispatch (PurchaseManager::DispatchResult, BillingBridge onResult) after iap_purchase_started. Likely a callback running on a freed or stale store screen when the purchase returns after a scene change. Check object lifetime for the store screen and purchase callbacks on both platforms.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. navmesh_expand_overflow

22 users (7% of affected users), 31 reports.

NavMesh::ExpandNode recurses until the AI thread hits its stack guard page (stack overflow), almost always on Harbour_02 checkpoints 3 to 5. Affects both platforms on 2.3.2 to 2.4.1. Check for a missing depth limit or visited set in the navmesh expansion, and its recursion depth on Harbour_02.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 7. vk_swapchain_out_of_date

19 users (6% of affected users), 27 reports.

Android render thread aborts with the assertion VK_ERROR_OUT_OF_DATE_KHR not handled in VkRenderer::RecreateSwapchain/Present after orientation_changed or split-screen window_resized. Affects Mali-G52/G715/G78 devices (Galaxy A14, Pixel 8, Galaxy S10) on Android 12 to 16. Check that out-of-date results trigger a swapchain recreate instead of an assert.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 8. gamepad_poll_controller

16 users (5% of affected users), 24 reports.

GamepadDevice::Poll on the input thread dereferences a stale device handle, nearly always right after controller_disconnected. Affects iOS and Android players using controllers. Check that the device list is updated and the handle is cleared on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. texture_streaming_low_mem

13 users (4% of affected users), 22 reports.

TextureCache::Acquire and Release fault on the streaming thread while MipStreamer uploads mips, right after texture_quality_reduced steps (high to medium to low) triggered by memory_warning. Likely a race between texture eviction and upload under memory pressure. Check the texture cache's eviction and upload synchronization.

Rule: `{"top_frame_contains": "TextureCache"}`

## 10. save_chunk_inv2

10 users (3% of affected users), 45 reports.

Assert 'chunk INV2 not recognised' in save_serializer.cpp aborts the main thread after cloud_save_downloaded at the main menu. The cloud save likely contains a newer or unknown INV2 chunk, or a version mismatch between saves from 2.4.x and older clients. Check the save format version and cloud save compatibility for 2.4.0 and 2.4.1 users; about 10 users affected on both platforms.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 7 turns, 20 tool calls, 24.4s, $0.006. Stopped: finished.
