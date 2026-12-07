# Crash triage report

500 reports from 272 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_acquire | 90 | 184 |
| 2 | streaming_mip_texture_race | 48 | 69 |
| 3 | adreno_vk_pipeline_compile | 43 | 99 |
| 4 | audio_voicebuffer_foreground | 33 | 53 |
| 5 | gamepad_poll_disconnect | 26 | 37 |
| 6 | oom_ios_low_ram | 17 | 43 |

## 1. canyon_chunk_texture_acquire

90 users (33% of affected users), 184 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6–c8. Only in 2.4.0, both platforms, so likely a 2.4.0 regression that is fixed in 2.4.1. Check the texture handle lookup for those chunks.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "thread": ["main"]}`

## 2. streaming_mip_texture_race

48 users (18% of affected users), 69 reports.

Streaming-thread crashes in TextureCache Acquire/Release during MipStreamer uploads right after a memory warning and texture_quality_reduced. This looks like a race between the quality downgrade freeing textures and in-flight mip uploads. Check the locking/lifetime in the cache eviction path.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. adreno_vk_pipeline_compile

43 users (16% of affected users), 99 reports.

Render-thread SIGSEGV inside vulkan.adreno.so vkCreateGraphicsPipelines from VkPipelineCache::Compile, Adreno GPUs only, often at app launch. It is a driver crash on pipeline compile, seen across 2.3.2–2.4.1. Check the pipeline cache data/shader specializations and consider a driver workaround or blocklist.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. audio_voicebuffer_foreground

33 users (12% of affected users), 53 reports.

Audio-thread crash in VoiceBuffer::Read / AudioMixer::MixVoices right after app_background then app_foreground. Voice buffers are probably released or invalidated on background while the mixer is still running. Check the audio lifecycle/resume handling.

Rule: `{"thread": ["audio"]}`

## 5. gamepad_poll_disconnect

26 users (10% of affected users), 37 reports.

Input-thread crash in GamepadDevice::Poll right after controller_disconnected. The device object is probably freed while the input thread still polls it. Check the lifetime and locking of the device list on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice"}`

## 6. oom_ios_low_ram

17 users (6% of affected users), 43 reports.

iOS OS memory-pressure kills on ≤3GB devices (iPhone XR, SE 2, iPad 9) after Citadel_02 scene load and memory warnings. Stacks are random; heavier in 2.4.1. Check Citadel_02 memory footprint and low-RAM budgets.

Rule: `{"exception_contains": "OOM"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 4 turns, 14 tool calls, 14.6s, $0.075. Stopped: finished.
