# Crash triage report

500 reports from 272 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_main | 90 | 184 |
| 2 | texture_mip_streaming_thread | 48 | 69 |
| 3 | vk_pipeline_compile_launch | 43 | 99 |
| 4 | audio_voice_buffer_resume | 33 | 53 |
| 5 | gamepad_disconnect_poll | 26 | 37 |
| 6 | ios_memory_kill_citadel | 17 | 43 |

## 1. canyon_chunk_texture_main

90 users (33% of affected users), 184 reports.

Main-thread SIGSEGV/EXC_BAD_ACCESS in TextureCache::Acquire > MaterialInstance::Bind > LevelStreamer::ActivateChunk, almost always right after chunk_activate of canyon_03_c6/c7/c8 in Canyon_03; all on app 2.4.0 (184 reports, 90 users, iOS and Android, across RAM sizes). Likely a stale or unloaded material/texture pointer when canyon chunks activate, possibly racing with texture eviction. Check the chunk activation path for canyon_03 and the texture lifetime when MaterialInstance::Bind runs on the main thread.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["main"]}`

## 2. texture_mip_streaming_thread

48 users (18% of affected users), 69 reports.

Streaming-thread crashes in TextureCache::Acquire/Release via MipStreamer::UploadNextMip, each preceded by memory_warning and texture_quality_reduced (high->medium->low). Affects mostly Android (43) and iOS (26), 2.4.0 and 2.4.1, often on low-to-mid RAM devices. Likely the mip streamer keeps using texture slots that the memory-pressure downgrade has freed. Check texture quality downgrade and eviction ordering against in-flight mip uploads.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. vk_pipeline_compile_launch

43 users (16% of affected users), 99 reports.

Android-only SIGSEGV on the render thread inside vkCreateGraphicsPipelines via VkPipelineCache::Compile, almost always at app_launch. Spread across Adreno 6xx/5xx and Mali-less Adreno devices (Galaxy S22, Moto G Power, A52, Redmi Note 10, OnePlus 9), Android 12 to 16, all app versions. Likely a Vulkan driver or pipeline cache bug on Adreno drivers (V@0502.0). Check the pipeline cache load/compile path at startup and test on Adreno devices.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. audio_voice_buffer_resume

33 users (12% of affected users), 53 reports.

Audio-thread crashes in VoiceBuffer::Read and AudioMixer::MixVoices (via oboe/AAudio on Android and AudioToolbox on iOS), every one right after app_background then app_foreground. Affects both platforms and all versions including 2.3.2. Likely voice buffers are freed or invalid after the app is backgrounded and audio focus/route changes, and are not rebuilt on resume. Check audio focus loss and route change handling and the foreground resume path.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 5. gamepad_disconnect_poll

26 users (10% of affected users), 37 reports.

Input-thread crashes in GamepadDevice::Poll > InputRouter::Dispatch, each immediately after controller_disconnected. Affects iOS and Android across versions, including 2.3.2. Likely the gamepad handle is dereferenced after the controller is torn down. Check controller disconnect handling and make the poll loop tolerate removed devices.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. ios_memory_kill_citadel

17 users (6% of affected users), 43 reports.

iOS OS memory-pressure kills (OOM_KILL) on devices with 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen), usually after memory_warning during scene_load Citadel_02. The stack top is wherever the process happened to be, so this is a memory-budget issue, not a code fault. Check memory use in Citadel_02 on low-RAM iOS devices and reduce peak allocation or texture budget there.

Rule: `{"exception_contains": "OOM"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 21 tool calls, 27.8s, $0.008. Stopped: finished.
