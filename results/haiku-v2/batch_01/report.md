# Crash triage report

500 reports from 296 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_buffer_resume | 107 | 157 |
| 2 | android_vk_pipeline_compile | 40 | 84 |
| 3 | ios_low_ram_memory_kill | 30 | 58 |
| 4 | store_purchase_complete_crash | 24 | 37 |
| 5 | navmesh_expand_stack_overflow | 22 | 31 |
| 6 | render_swapchain_out_of_date | 19 | 27 |
| 7 | gamepad_disconnect_input_crash | 16 | 24 |
| 8 | texture_streaming_memory_pressure | 13 | 22 |
| 9 | save_chunk_inv2_assert | 10 | 45 |

## 1. audio_voice_buffer_resume

107 users (36% of affected users), 157 reports.

Audio thread crashes (EXC_BAD_ACCESS / SIGSEGV) in VoiceBuffer::Read, reached through AudioMixer::MixVoices, and every report follows app_background then app_foreground. Likely cause: voice buffers are freed or the audio device/mixer is re-created on resume without resetting the voice list. Affects both iOS (about 60%) and Android, across all RAM sizes and app versions 2.3.2 to 2.4.1. Check the resume and audio-focus/route-change path first, especially audio_route_changed and audio_interruption handling.

Rule: `{"thread": ["audio"]}`

## 2. android_vk_pipeline_compile

40 users (14% of affected users), 84 reports.

Render thread segfaults inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) called from VkPipelineCache::Compile, almost always right after app_launch. Affects Android only, on Adreno 6xx/7xx GPUs across many devices (Moto G Power, Galaxy S22, A52, Redmi Note 10, OnePlus 9), all app versions. Check the pipeline cache load/compile path at startup and whether a cached pipeline or driver-specific shader variant is being used; test on the listed Adreno driver versions (V@0502.0 dominates).

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. ios_low_ram_memory_kill

30 users (10% of affected users), 58 reports.

iOS processes killed by the OS under memory pressure (OOM_KILL), only on devices with 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen; A12/A13 GPUs). Almost always preceded by memory_warning, mostly while loading scene Citadel_02. The top frame is incidental (PhysicsWorld, AudioBank, ParticleSystem, TextureCache). Check peak memory during Citadel_02 load on low-RAM devices, and consider lowering asset budgets or quality tiers for these devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. store_purchase_complete_crash

24 users (8% of affected users), 37 reports.

Main thread crash in StoreScreen::OnPurchaseComplete, reached through PurchaseManager::DispatchResult and the billing callback, always after iap_purchase_started. Affects iOS and Android across app versions, including 2.3.2. Likely cause: the purchase result arrives after the store screen or its state has been released, so the callback uses a stale object. Check the callback lifetime and whether the store is dismissed while a purchase is pending.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. navmesh_expand_stack_overflow

22 users (7% of affected users), 31 reports.

AI thread hits the stack guard page in recursive NavMesh::ExpandNode, on the Harbour_02 scene after checkpoints 3 to 5. Affects iOS and Android across RAM sizes and app versions. Likely cause: recursion depth grows with the size of the navmesh on this level, so the stack overflows. Check whether ExpandNode is recursive and needs an explicit stack or a depth cap, and check the navmesh data for Harbour_02.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 6. render_swapchain_out_of_date

19 users (6% of affected users), 27 reports.

Android render thread SIGABRT from 'VK_ERROR_OUT_OF_DATE_KHR not handled' in VkRenderer::Present or RecreateSwapchain, after orientation_changed or window_resized into split screen. Affects Android only, across Mali and Adreno GPUs and devices (Galaxy A14, Pixel 8, Galaxy S10). Check that swapchain recreation handles out-of-date results on rotation and split-screen resize.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 7. gamepad_disconnect_input_crash

16 users (5% of affected users), 24 reports.

Input thread crashes in GamepadDevice::Poll via InputRouter::Dispatch, always just after controller_disconnected. Affects iOS and Android, across all versions. Likely cause: the device handle is freed on disconnect but still polled. Check the disconnect handler and make sure polling stops or the handle is cleared before the device is released.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. texture_streaming_memory_pressure

13 users (4% of affected users), 22 reports.

Streaming thread crashes in TextureCache::Acquire or Release (via MipStreamer::UploadNextMip) after memory_warning and texture_quality_reduced steps (high to medium, medium to low). Likely cause: a texture is evicted or freed during quality downgrade while the streamer still uses it. Affects both platforms, mostly in 2.4.0 and 2.4.1. Check the texture eviction and quality-downgrade path for races with the streaming thread.

Rule: `{"thread": ["streaming"]}`

## 9. save_chunk_inv2_assert

10 users (3% of affected users), 45 reports.

Main thread SIGABRT from an assertion 'chunk INV2 not recognised' in SaveSerializer::ReadChunk, triggered right after cloud_save_downloaded at menu open. Likely cause: a cloud save written in a newer or different format (INV2 chunk) is downloaded and the reader does not handle it. Affects both platforms on app 2.4.0 and 2.4.1. Check the save format version and cloud-sync compatibility, and whether a fallback or migration exists for unknown chunks.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 26 tool calls, 33.9s, $0.009. Stopped: finished.
