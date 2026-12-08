# Crash triage report

500 reports from 272 users, 7 groups, 0 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_acquire | 90 | 184 |
| 2 | mip_streamer_quality_reduction_race | 48 | 69 |
| 3 | adreno_vk_pipeline_cache_compile | 43 | 99 |
| 4 | audio_voicebuffer_after_foreground | 33 | 53 |
| 5 | gamepad_poll_after_disconnect | 26 | 37 |
| 6 | ios_lowmem_oom_citadel | 17 | 43 |
| 7 | network_reconnect_stale_callbacks | 15 | 15 |

## 1. canyon_chunk_texture_acquire

90 users (33% of affected users), 184 reports.

2.4.0-only main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6-c8, on both platforms. Likely a regression in 2.4.0 (fixed in 2.4.1) with a missing or unloaded texture for those chunks. Check the Canyon_03 chunk assets and the Acquire null/lifetime handling.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "LevelStreamer::ActivateChunk"}`

## 2. mip_streamer_quality_reduction_race

48 users (18% of affected users), 69 reports.

Streaming-thread crashes in TextureCache Acquire/Release from MipStreamer::UploadNextMip right after a memory_warning and texture_quality_reduced. Likely a race between quality downgrade freeing textures and in-flight mip uploads. Affects all versions and both platforms. Check the locking or lifetime between the quality change and the streamer.

Rule: `{"frame_contains": "MipStreamer"}`

## 3. adreno_vk_pipeline_cache_compile

43 users (16% of affected users), 99 reports.

Android render-thread crash inside vulkan.adreno.so vkCreateGraphicsPipelines, called from VkPipelineCache::Compile. It is mostly at launch and affects only Adreno GPUs across all versions. Likely a bad or stale pipeline cache blob or a driver bug. Check cache validation and versioning, and consider a fallback or a driver denylist.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. audio_voicebuffer_after_foreground

33 users (12% of affected users), 53 reports.

Audio-thread crash in AudioMixer::MixVoices / VoiceBuffer::Read right after app_background then app_foreground. Voice buffers are likely released or invalidated on backgrounding while the mixer still reads them. Affects both platforms and all versions. Check the audio lifecycle and synchronization on resume.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 5. gamepad_poll_after_disconnect

26 users (10% of affected users), 37 reports.

Input-thread crash in GamepadDevice::Poll immediately after controller_disconnected, on both platforms and all versions. The device object is likely freed while InputRouter still polls it. Check the disconnect handling and device lifetime.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. ios_lowmem_oom_citadel

17 users (6% of affected users), 43 reports.

OOM kills on 3GB iOS devices (iPhone XR, SE 2, iPad 9) after memory warnings, mostly around the Citadel_02 scene. The top frames vary because the kill is incidental. Heavier in 2.4.1. Reduce the Citadel_02 memory footprint and respond to memory warnings earlier on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 7. network_reconnect_stale_callbacks

15 users (6% of affected users), 15 reports.

Small scattered group of main-thread crashes in Telemetry::Enqueue, LeaderboardView::Refresh, JsonReader::ParseValue, AdBridge::OnClosed and HapticsDriver::Play, often after network_reconnect. Likely stale or null objects after a reconnect or in a response handler. Low volume, so check Telemetry and Leaderboard first.

Rule: `{"any_of": [{"top_frame_contains": "Telemetry::Enqueue"}, {"top_frame_contains": "LeaderboardView"}, {"top_frame_contains": "JsonReader"}, {"top_frame_contains": "AdBridge"}, {"top_frame_contains": "HapticsDriver"}]}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 6 turns, 17 tool calls, 26.0s, $0.095. Stopped: finished.
