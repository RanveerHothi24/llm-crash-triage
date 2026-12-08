# Crash triage report

500 reports from 272 users, 7 groups, 0 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_cache_acquire_canyon | 138 | 253 |
| 2 | vk_pipeline_compile_adreno | 43 | 99 |
| 3 | voice_buffer_read_audio | 30 | 38 |
| 4 | gamepad_poll_disconnect | 26 | 37 |
| 5 | oom_kill_low_ram_ios | 17 | 43 |
| 6 | audio_mixer_background | 15 | 15 |
| 7 | main_thread_engine_misc | 15 | 15 |

## 1. texture_cache_acquire_canyon

138 users (51% of affected users), 253 reports.

Largest group (253 reports, about 138 users, mostly v2.4.0), crashing in TextureCache::Acquire (plus 14 in TextureCache::Release) during canyon_03 chunk activation (c6, c7, c8), usually right after texture quality was reduced high->medium or medium->low under memory pressure. Likely a texture streaming bug where textures are freed or invalidated while chunks are still activating, or a memory budget that is exhausted on mid-range Android and iOS devices. Check the chunk activation and texture eviction path in canyon_03 first, and whether the 2.4.0 streaming changes altered the quality downgrade logic.

Rule: `{"top_frame_contains": "TextureCache"}`

## 2. vk_pipeline_compile_adreno

43 users (16% of affected users), 99 reports.

99 reports, all Android, crashing with SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) on the render thread, almost all right after app_launch. Affects Adreno 610/612/618/660/730 GPUs across v2.3.2 to v2.4.1, and most reports are from Android 15 and 16. Check pipeline cache creation at startup, the driver version (V@0502.0), and whether the pipeline cache is shared or pre-warmed on launch.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. voice_buffer_read_audio

30 users (11% of affected users), 38 reports.

38 reports on the audio thread crashing in VoiceBuffer::Read under AudioMixer::MixVoices, spread across Android and iOS, with the last breadcrumb always app_foreground after app_background. Likely a voice buffer freed or invalidated during background/foreground transitions or audio focus/route changes. Check the audio teardown and resume path and the buffer lifetime when the app returns to the foreground.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 4. gamepad_poll_disconnect

26 users (10% of affected users), 37 reports.

37 reports on the input thread crashing in GamepadDevice::Poll, almost always right after controller_disconnected. Likely a stale controller device pointer still polled after disconnect, on both iOS and Android (affects Bluetooth controllers and the iPad). Check the device removal path and whether Poll is guarded against a device that was removed from the list.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. oom_kill_low_ram_ios

17 users (6% of affected users), 43 reports.

43 iOS reports, all OS memory-pressure kills (OOM_KILL) on devices with 3GB RAM (iPhone XR, iPhone SE 2nd gen, iPad 9th gen; A12/A13 GPUs). They happen during scene_load Citadel_02 after a memory_warning, in main-thread frames such as LevelStreamer::Tick, PhysicsWorld::Step and ParticleSystem::Update. Check the Citadel_02 memory budget and set lower-memory settings for devices with 3GB RAM.

Rule: `{"exception_contains": "OOM_KILL"}`

## 6. audio_mixer_background

15 users (6% of affected users), 15 reports.

15 reports on the audio thread crashing in AudioMixer::MixVoices (via AURemoteIO on iOS and oboe/AAudio callbackLoop on Android), again always right after app_foreground following app_background. It is likely the same audio resume bug as voice_buffer_read_audio, with a different entry point. Check the audio session and stream restart after backgrounding, and fix it together with the voice buffer group.

Rule: `{"top_frame_contains": "AudioMixer"}`

## 7. main_thread_engine_misc

15 users (6% of affected users), 15 reports.

Low-confidence catch-all: 15 scattered main-thread crashes (Telemetry::Enqueue, LeaderboardView::Refresh, JsonReader::ParseValue, AdBridge::OnClosed, HapticsDriver::Play) all under Engine::RunFrame, with no shared breadcrumb (network_reconnect in about half). They may share a stale-object or dangling-pointer cause in the main loop. Review these individually before treating them as one bug.

Rule: `{"any_of": [{"top_frame_contains": "Telemetry"}, {"top_frame_contains": "LeaderboardView"}, {"top_frame_contains": "JsonReader"}, {"top_frame_contains": "AdBridge"}, {"top_frame_contains": "HapticsDriver"}]}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 8 turns, 21 tool calls, 29.3s, $0.007. Stopped: finished.
