# Crash triage report

500 reports from 296 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voice_buffer_read | 86 | 105 |
| 2 | audio_mixer_mixvoices | 45 | 52 |
| 3 | vk_pipeline_compile_adreno | 40 | 84 |
| 4 | ios_low_memory_oom | 27 | 50 |
| 5 | store_purchase_complete | 24 | 37 |
| 6 | navmesh_stack_overflow_harbour | 22 | 31 |
| 7 | texture_stream_low_memory | 21 | 30 |
| 8 | vk_out_of_date_swapchain | 19 | 27 |
| 9 | gamepad_disconnect_poll | 16 | 24 |
| 10 | save_chunk_inv2 | 10 | 45 |

## 1. voice_buffer_read

86 users (29% of affected users), 105 reports.

Audio thread dereferences an invalid voice buffer in VoiceBuffer::Read during mixing (via AudioMixer::MixVoices). It is the largest group, spans both platforms and all versions, and nearly always follows app_background then app_foreground, which suggests an audio teardown or resume race. Check voice buffer lifetime across background/foreground transitions.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. audio_mixer_mixvoices

45 users (15% of affected users), 52 reports.

Audio mixer dereferences an invalid voice or stream in AudioMixer::MixVoices during the audio callback (through oboe or AURemoteIO). It is often preceded by audio_route_changed or audio_interruption_began on iOS and Android. It may share a root cause with voice_buffer_read, so check them together and focus on the output stream reset on route change or interruption.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 3. vk_pipeline_compile_adreno

40 users (14% of affected users), 84 reports.

Segfault inside the Adreno Vulkan driver during vkCreateGraphicsPipelines via VkPipelineCache::Compile on the render thread. Affects many Android Adreno devices (Moto G Power, Galaxy S22, A52, Redmi Note 10, OnePlus 9) across all app versions, mostly at app launch. Check the pipeline cache loading and compile path, and whether a driver-specific workaround or a cache reset is needed.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. ios_low_memory_oom

27 users (9% of affected users), 50 reports.

iOS devices with 3 GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12 and A13 GPUs) are killed by the OS under memory pressure. Most happen on scene_load Citadel_02, often after memory_warning, with frames in PhysicsWorld::Step, AudioBank::Load, ParticleSystem::Update and LevelStreamer. Check Citadel_02 peak memory and asset streaming budgets for low-RAM devices.

Rule: `{"exception_contains": "OOM"}`

## 5. store_purchase_complete

24 users (8% of affected users), 37 reports.

Crash in StoreScreen::OnPurchaseComplete when the billing result is dispatched back to the store screen, on the main thread. It happens after iap_purchase_started, and the last scene varies, so the callback probably fires on a stale or released screen object after a scene change. Check the purchase callback lifetime and whether the screen is still alive when the billing result arrives.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. navmesh_stack_overflow_harbour

22 users (7% of affected users), 31 reports.

Stack guard page hit from recursive NavMesh::ExpandNode on the AI thread, after checkpoints on Harbour_02 (cp3 to cp5). It affects iOS and Android across all versions. Check whether ExpandNode recursion is bounded, and whether the navmesh for Harbour_02 creates deep or cyclic expansion.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 7. texture_stream_low_memory

21 users (7% of affected users), 30 reports.

Faults in TextureCache::Acquire and Release on the streaming thread, usually right after memory_warning and texture_quality_reduced events (high to medium to low). It also includes some OOM kills, mostly on lower-RAM iOS devices. Check for a race between texture quality downgrades and in-flight mip uploads, and whether freed textures are still referenced.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 8. vk_out_of_date_swapchain

19 users (6% of affected users), 27 reports.

Android render thread asserts with VK_ERROR_OUT_OF_DATE_KHR in VkRenderer::Present or RecreateSwapchain and the error is not handled. It happens after orientation changes or split-screen window resizes, on Mali GPUs (Galaxy A14, Pixel 8, Galaxy S10 and similar). Check swapchain recreation on out-of-date results and the orientation/resize handling.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 9. gamepad_disconnect_poll

16 users (5% of affected users), 24 reports.

Input thread dereferences a freed gamepad device in GamepadDevice::Poll, and every crash follows controller_disconnected. It affects iOS and Android across versions. Check that the device list is updated and the handle is invalidated on controller disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 10. save_chunk_inv2

10 users (3% of affected users), 45 reports.

The save deserializer asserts on an unrecognised chunk 'INV2' in a downloaded cloud save, so the app aborts on the main menu right after cloud_save_downloaded. Affects both platforms across app 2.4.0, 2.4.1 and 2.3.2 (about 10 users), which points to a save-format change that older or newer builds don't agree on. Check the save format version bump and the cloud save migration path first.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 8 turns, 28 tool calls, 29.9s, $0.009. Stopped: finished.
