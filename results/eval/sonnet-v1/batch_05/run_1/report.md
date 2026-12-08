# Crash triage report

500 reports from 272 users, 9 groups, 1 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_acquire | 90 | 184 |
| 2 | adreno_pipeline_cache_compile | 43 | 99 |
| 3 | mip_streamer_quality_reduction | 39 | 55 |
| 4 | voicebuffer_after_background | 30 | 38 |
| 5 | gamepad_poll_disconnect | 26 | 37 |
| 6 | citadel_oom_low_ram_ios | 17 | 43 |
| 7 | audiomixer_after_background | 15 | 15 |
| 8 | network_reconnect_stale_callbacks | 14 | 14 |
| 9 | mip_streamer_release_race | 13 | 14 |

## 1. canyon_chunk_texture_acquire

90 users (33% of affected users), 184 reports.

Crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6–c8. It is exclusive to 2.4.0 on both platforms, so it is likely a regression. Check texture/material references for those chunks and the 2.4.1 fix status.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "LevelStreamer::ActivateChunk"}`

## 2. adreno_pipeline_cache_compile

43 users (16% of affected users), 99 reports.

Android-only render-thread crash inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile, mostly at app launch. It hits Adreno GPUs on all app versions. Check the pipeline cache blob validity and driver version 0502 handling, and consider a fallback or cache invalidation.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. mip_streamer_quality_reduction

39 users (14% of affected users), 55 reports.

Streaming-thread crash in TextureCache::Acquire from MipStreamer::UploadNextMip after a memory_warning and texture_quality_reduced. This looks like a race between quality downgrade freeing textures and mip uploads. Affects all versions and both platforms.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "MipStreamer"}`

## 4. voicebuffer_after_background

30 users (11% of affected users), 38 reports.

Audio-thread crash in VoiceBuffer::Read, called from AudioMixer::MixVoices, right after app_background and app_foreground. Voice buffers are probably released on background and still read on resume. Affects both platforms and all versions.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 5. gamepad_poll_disconnect

26 users (10% of affected users), 37 reports.

Input-thread crash in GamepadDevice::Poll immediately after controller_disconnected. The device object is likely freed while the input thread still polls it. Affects all versions and both platforms.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. citadel_oom_low_ram_ios

17 users (6% of affected users), 43 reports.

Out-of-memory kills on 3GB iOS devices (iPhone XR, SE 2, iPad 9) after memory warnings, mostly in Citadel_02. Reduce the memory footprint of that scene or the low-end texture budget. 2.4.1 is over-represented.

Rule: `{"exception_contains": "OOM_KILL"}`

## 7. audiomixer_after_background

15 users (6% of affected users), 15 reports.

Audio-thread crash in AudioMixer::MixVoices itself, again after a background/foreground cycle. It is probably the same lifecycle bug as the VoiceBuffer group. Fix them together.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 8. network_reconnect_stale_callbacks

14 users (5% of affected users), 14 reports.

Scattered main-thread crashes in Telemetry::Enqueue, LeaderboardView::Refresh, JsonReader::ParseValue and AdBridge::OnClosed, often after network_reconnect. These are low-count and may be several small bugs, but they share a theme of stale network or callback state. Check for null or dangling objects after reconnect.

Rule: `{"any_of": [{"top_frame_contains": "Telemetry::"}, {"top_frame_contains": "LeaderboardView"}, {"top_frame_contains": "JsonReader"}, {"top_frame_contains": "AdBridge"}]}`

## 9. mip_streamer_release_race

13 users (5% of affected users), 14 reports.

Same MipStreamer/quality-reduction race as the previous group, but faulting in TextureCache::Release. Fix both together by synchronizing texture eviction with the streaming thread.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache"}], "frame_contains": "MipStreamer"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 6 turns, 17 tool calls, 26.7s, $0.104. Stopped: finished.
