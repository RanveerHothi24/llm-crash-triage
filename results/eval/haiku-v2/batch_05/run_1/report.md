# Crash triage report

500 reports from 272 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_acquire | 90 | 184 |
| 2 | mip_streamer_texture_upload | 48 | 69 |
| 3 | vk_pipeline_compile_android | 43 | 99 |
| 4 | audio_voice_buffer_foreground | 33 | 53 |
| 5 | gamepad_disconnect_poll | 26 | 37 |
| 6 | ios_memory_kill_citadel | 17 | 43 |

## 1. canyon_chunk_texture_acquire

90 users (33% of affected users), 184 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk while streaming Canyon_03 chunks c6 to c8. Only app 2.4.0, on both iOS and Android across many GPUs and RAM sizes, so this is a 2.4.0 content/streaming regression rather than a device issue. Check the texture handle lifetime when chunks activate on Canyon_03, and compare against 2.4.1, which appears to have fixed it.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "thread": ["main"], "none_of": [{"exception_contains": "OOM"}]}`

## 2. mip_streamer_texture_upload

48 users (18% of affected users), 69 reports.

Streaming thread crashes in TextureCache::Acquire or TextureCache::Release via MipStreamer::UploadNextMip. It almost always follows a memory_warning and a texture_quality_reduced downgrade (high to medium, or medium to low), which suggests the texture cache is freed or invalidated during the quality change while the streamer still uses it. Affects low-RAM Android and iOS devices across app versions. Check the synchronization between the quality-downgrade path and the streaming thread.

Rule: `{"thread": ["streaming"]}`

## 3. vk_pipeline_compile_android

43 users (16% of affected users), 99 reports.

Android render thread SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) called from VkPipelineCache::Compile, mostly right after app_launch. Affects Adreno 6xx/7xx and 61x GPUs on driver V@0502.0 across all app versions, which points to a driver or pipeline-cache issue. Check pipeline cache loading at startup and test against that driver version.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. audio_voice_buffer_foreground

33 users (12% of affected users), 53 reports.

Audio thread crashes in VoiceBuffer::Read or AudioMixer::MixVoices (AAudio/Oboe on Android, AudioToolbox on iOS), always right after app_background then app_foreground. Likely voice or audio buffers are freed or left stale across background and foreground or audio route changes. Affects Android (Galaxy A14, Redmi Note 10, Mali-G52) and iOS across all versions. Check the audio resume path and audio focus and route change handling.

Rule: `{"thread": ["audio"]}`

## 5. gamepad_disconnect_poll

26 users (10% of affected users), 37 reports.

Input thread crashes in GamepadDevice::Poll after controller_disconnected, so the poll still uses a released gamepad device. Affects controller users on iOS and Android across versions. Check that device handles are cleared or the poll loop is guarded when a controller disconnects.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. ios_memory_kill_citadel

17 users (6% of affected users), 43 reports.

iOS OS-level memory kills (OOM_KILL, 'terminated under memory pressure') on 3GB-RAM devices such as iPhone XR, SE 2nd gen and iPad 9th gen. They happen after memory_warning, mostly right after loading Citadel_02, and the stack is wherever the code was when it was killed. Check the memory budget for Citadel_02 on low-RAM iOS devices and how warnings are handled.

Rule: `{"exception_contains": "OOM"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 20 tool calls, 24.5s, $0.007. Stopped: finished.
