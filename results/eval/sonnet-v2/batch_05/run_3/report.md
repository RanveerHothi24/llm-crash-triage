# Crash triage report

500 reports from 272 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_null | 90 | 184 |
| 2 | mip_streamer_quality_reduce_race | 48 | 69 |
| 3 | adreno_vk_pipeline_compile | 43 | 99 |
| 4 | audio_voice_after_background | 33 | 53 |
| 5 | gamepad_disconnect_poll | 26 | 37 |
| 6 | oom_ios_lowram | 17 | 43 |

## 1. canyon_chunk_texture_null

90 users (33% of affected users), 184 reports.

Main-thread crash in TextureCache::Acquire from MaterialInstance::Bind during canyon_03 chunk activation (c6/c7/c8). Only app 2.4.0, both platforms. Check texture acquisition for those chunks' materials.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "thread": ["main"]}`

## 2. mip_streamer_quality_reduce_race

48 users (18% of affected users), 69 reports.

Streaming-thread crash in TextureCache Acquire/Release from MipStreamer::UploadNextMip after memory_warning and texture_quality_reduced. Likely race between quality reduction freeing textures and mip uploads. Check locking/lifetime.

Rule: `{"thread": ["streaming"]}`

## 3. adreno_vk_pipeline_compile

43 users (16% of affected users), 99 reports.

Render-thread crash inside Adreno Vulkan driver (vkCreateGraphicsPipelines) during VkPipelineCache::Compile, Android only, often right at app launch, all versions. Check the pipeline cache data and driver workaround.

Rule: `{"top_frame_contains": "VkPipelineCache"}`

## 4. audio_voice_after_background

33 users (12% of affected users), 53 reports.

Audio-thread crash in VoiceBuffer::Read / AudioMixer::MixVoices right after app_background -> app_foreground. Voice buffers likely freed on background. Both platforms, all versions.

Rule: `{"thread": ["audio"]}`

## 5. gamepad_disconnect_poll

26 users (10% of affected users), 37 reports.

Input-thread crash in GamepadDevice::Poll right after controller_disconnected; device is polled after being removed. Both platforms, all versions.

Rule: `{"thread": ["input"]}`

## 6. oom_ios_lowram

17 users (6% of affected users), 43 reports.

iOS 3GB devices (XR, SE2, iPad 9) killed under memory pressure, mostly after Citadel_02 load and memory warnings; skews to 2.4.1. Check Citadel_02 memory footprint and low-memory handling.

Rule: `{"exception_contains": "OOM"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 4 turns, 15 tool calls, 13.9s, $0.043. Stopped: finished.
