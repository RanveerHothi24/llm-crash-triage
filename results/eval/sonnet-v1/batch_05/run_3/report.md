# Crash triage report

500 reports from 272 users, 9 groups, 1 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_acquire | 90 | 184 |
| 2 | adreno_vk_pipeline_cache | 43 | 99 |
| 3 | mipstreamer_quality_reduction | 39 | 55 |
| 4 | voicebuffer_after_background | 30 | 38 |
| 5 | gamepad_poll_disconnect | 26 | 37 |
| 6 | oom_low_ram_ios_citadel | 17 | 43 |
| 7 | audio_mixer_after_background | 15 | 15 |
| 8 | network_reconnect_stale_callbacks | 14 | 14 |
| 9 | mipstreamer_release_race | 13 | 14 |

## 1. canyon_chunk_texture_acquire

90 users (33% of affected users), 184 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6–c8. Only 2.4.0, both platforms. Check texture/material handling for those chunks changed in 2.4.0 (appears fixed in 2.4.1).

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "LevelStreamer::ActivateChunk"}`

## 2. adreno_vk_pipeline_cache

43 users (16% of affected users), 99 reports.

Render thread SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile, often at app launch. Android Adreno only, all versions. Check the pipeline cache blob validity or driver version 0502 workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. mipstreamer_quality_reduction

39 users (14% of affected users), 55 reports.

Streaming thread crashes in TextureCache::Acquire from MipStreamer::UploadNextMip right after memory_warning and texture_quality_reduced. Likely a race between quality downgrade freeing textures and mip uploads. Both platforms, all versions.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "MipStreamer"}`

## 4. voicebuffer_after_background

30 users (11% of affected users), 38 reports.

Audio thread crash in VoiceBuffer::Read right after app_background then app_foreground. Likely voice buffers released on background while the mixer still reads them. Both platforms, all versions.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 5. gamepad_poll_disconnect

26 users (10% of affected users), 37 reports.

Input thread crash in GamepadDevice::Poll immediately after controller_disconnected; device is likely used after removal. Both platforms, all versions. Guard or lock the device list on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. oom_low_ram_ios_citadel

17 users (6% of affected users), 43 reports.

OS memory-pressure kills on 3GB iOS devices (iPhone XR, SE 2, iPad 9) after loading Citadel_02 and memory warnings. Mostly 2.4.1. Reduce the memory footprint of Citadel_02 and respond to memory warnings earlier.

Rule: `{"exception_contains": "OOM_KILL"}`

## 7. audio_mixer_after_background

15 users (6% of affected users), 15 reports.

Audio thread crash in AudioMixer::MixVoices after background/foreground; same lifecycle bug as voicebuffer_after_background with a different top frame. Fix together.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 8. network_reconnect_stale_callbacks

14 users (5% of affected users), 14 reports.

Scattered main-thread crashes in Telemetry::Enqueue, LeaderboardView::Refresh, JsonReader::ParseValue and AdBridge::OnClosed, often after network_reconnect. This is a low-volume group and the cause is a guess: stale or invalidated network objects after reconnect. Check the lifetime of objects across reconnect.

Rule: `{"any_of": [{"top_frame_contains": "Telemetry::Enqueue"}, {"top_frame_contains": "LeaderboardView::Refresh"}, {"top_frame_contains": "JsonReader::ParseValue"}, {"top_frame_contains": "AdBridge::OnClosed"}]}`

## 9. mipstreamer_release_race

13 users (5% of affected users), 14 reports.

Same MipStreamer/quality-reduction race, crashing in TextureCache::Release instead of Acquire. Fix together with mipstreamer_quality_reduction.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 6 turns, 17 tool calls, 26.1s, $0.078. Stopped: finished.
