# Crash triage report

500 reports from 272 users, 8 groups, 0 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_cache_canyon_streaming | 129 | 239 |
| 2 | vulkan_pipeline_compile_crash | 43 | 99 |
| 3 | voice_buffer_read_resume | 30 | 38 |
| 4 | gamepad_poll_disconnect | 26 | 37 |
| 5 | oom_citadel_low_ram | 17 | 43 |
| 6 | audio_mixer_voice_crash | 15 | 15 |
| 7 | main_thread_scattered_crashes | 15 | 15 |
| 8 | texture_release_streaming | 13 | 14 |

## 1. texture_cache_canyon_streaming

129 users (47% of affected users), 239 reports.

TextureCache::Acquire crashes (SIGSEGV/EXC_BAD_ACCESS) while activating Canyon_03 chunks c6-c8, mostly on main thread, almost all on app 2.4.0 across Android and iOS. Often preceded by memory_warning and texture_quality_reduced, so a texture handle is probably used after eviction or downgrade. Check the chunk activation path in MaterialInstance::Bind and LevelStreamer::ActivateChunk, and the texture eviction ordering under memory pressure.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 2. vulkan_pipeline_compile_crash

43 users (16% of affected users), 99 reports.

Android-only SIGSEGV inside vkCreateGraphicsPipelines via VkPipelineCache::Compile on the render thread, almost always right after app_launch. Affects Adreno GPUs (610/612/618/730/660) across app versions 2.3.2 to 2.4.1, with a 4 GB RAM split. Check the Adreno Vulkan driver pipeline cache handling and whether a cached pipeline blob from a previous version is loaded on launch.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. voice_buffer_read_resume

30 users (11% of affected users), 38 reports.

Audio-thread crashes in VoiceBuffer::Read via AudioMixer::MixVoices, almost always right after app_background then app_foreground, on both platforms. This suggests voice buffers are freed or invalidated when the app is suspended or the audio route/focus changes. Check the audio session teardown and restart path on foreground.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 4. gamepad_poll_disconnect

26 users (10% of affected users), 37 reports.

GamepadDevice::Poll on the input thread crashes right after controller_disconnected, across iOS and Android and app versions. Likely a stale controller handle is still polled after disconnect. Check that the device list is updated and the handle cleared on disconnect, and that Poll handles an empty list.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. oom_citadel_low_ram

17 users (6% of affected users), 43 reports.

iOS OOM_KILL on devices with 3 GB RA/ less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen), during or just after loading scene Citadel_02 following memory_warning. The memory budget is too high for these devices. Check Citadel_02 peak memory and whether the low-memory tier skips heavy assets.

Rule: `{"exception_contains": "OOM"}`

## 6. audio_mixer_voice_crash

15 users (6% of affected users), 15 reports.

Audio-thread crashes in AudioMixer::MixVoices (via oboe/AudioToolbox RemoteIO callbacks) after app_background then app_foreground, same pattern as the VoiceBuffer::Read group, so likely the same root cause. Check voice lifetime across audio focus loss and route changes; fixing the VoiceBuffer path should be verified against this one too.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 7. main_thread_scattered_crashes

15 users (6% of affected users), 15 reports.

Fifteen main-thread crashes spread over unrelated frames (Telemetry::Enqueue, LeaderboardView::Refresh, JsonReader::ParseValue, AdBridge::OnClosed, HapticsDriver::Play), each under Engine::RunFrame, with no shared breadcrumb or device pattern. They may be a shared dangling-object or lifetime problem in the frame loop, or just noise. Look at them individually first, and check whether they start in the same session as network_reconnect or achievement events.

Rule: `{"any_of": [{"top_frame_contains": "Telemetry::Enqueue"}, {"top_frame_contains": "LeaderboardView::Refresh"}, {"top_frame_contains": "JsonReader::ParseValue"}, {"top_frame_contains": "AdBridge::OnClosed"}, {"top_frame_contains": "HapticsDriver::Play"}]}`

## 8. texture_release_streaming

13 users (5% of affected users), 14 reports.

TextureCache::Release crashes on the streaming thread inside MipStreamer::UploadNextMip, following memory_warning and a texture quality downgrade (high->medium or medium->low). Likely a race where a mip is freed while the streamer still uploads it. Check the synchronization between texture release and the streaming upload thread during quality reduction.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 7 turns, 18 tool calls, 23.2s, $0.006. Stopped: finished.
