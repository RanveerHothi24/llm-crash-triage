# Crash triage report

500 reports from 272 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_acquire | 90 | 184 |
| 2 | mip_streamer_texture_quality_race | 48 | 69 |
| 3 | adreno_pipeline_cache_compile | 43 | 99 |
| 4 | audio_voicebuffer_after_foreground | 33 | 53 |
| 5 | gamepad_poll_disconnect | 26 | 37 |
| 6 | ios_low_ram_oom | 17 | 43 |

## 1. canyon_chunk_texture_acquire

90 users (33% of affected users), 184 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6-c8. Only on 2.4.0, both platforms. Check texture/material data for those chunks and the 2.4.0 change.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "thread": ["main"]}`

## 2. mip_streamer_texture_quality_race

48 users (18% of affected users), 69 reports.

Streaming-thread crash in TextureCache::Acquire/Release from MipStreamer::UploadNextMip after memory_warning and texture quality reduction. Likely race between quality downgrade freeing textures and the streamer. Check locking.

Rule: `{"thread": ["streaming"]}`

## 3. adreno_pipeline_cache_compile

43 users (16% of affected users), 99 reports.

Render-thread crash in the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile, often at app launch. Android Adreno only, all versions. Check the pipeline cache blob validity or driver workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. audio_voicebuffer_after_foreground

33 users (12% of affected users), 53 reports.

Audio-thread crash in VoiceBuffer::Read/AudioMixer::MixVoices right after app_foreground following background. Voice buffers likely released on background while the mixer still reads. All platforms/versions.

Rule: `{"thread": ["audio"]}`

## 5. gamepad_poll_disconnect

26 users (10% of affected users), 37 reports.

Input-thread crash in GamepadDevice::Poll right after controller_disconnected. Device object is probably freed while the input thread still polls it. Both platforms, all versions.

Rule: `{"thread": ["input"]}`

## 6. ios_low_ram_oom

17 users (6% of affected users), 43 reports.

OS memory-pressure kills on 3GB iOS devices (iPhone XR, SE 2, iPad 9) after Citadel_02 load and memory warnings. Stacks are random. Check Citadel_02 memory footprint; worst in 2.4.1.

Rule: `{"exception_contains": "OOM"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 4 turns, 15 tool calls, 14.7s, $0.067. Stopped: finished.
