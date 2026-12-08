# Crash triage report

500 reports from 272 users, 5 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_streaming_memory_pressure | 138 | 253 |
| 2 | vk_pipeline_compile_launch | 43 | 99 |
| 3 | audio_voice_buffer_resume | 33 | 53 |
| 4 | gamepad_disconnect_input | 26 | 37 |
| 5 | ios_oom_citadel | 17 | 43 |

## 1. texture_streaming_memory_pressure

138 users (51% of affected users), 253 reports.

Largest group (253 reports, ~138 users, 2.4.0 heavy), a bad-pointer crash in TextureCache::Acquire (and Release) on the main thread during Canyon_03 chunk activation (c6/c7/c8), and on the streaming thread in MipStreamer::UploadNextMip after memory_warning and texture_quality_reduced (high->medium, medium->low). Affects Android and iOS across RAM sizes, so it looks like a texture-streaming lifetime bug that memory pressure exposes. Check texture eviction/unload versus in-flight chunk activation and the quality-downgrade path, starting with Canyon_03 chunks.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 2. vk_pipeline_compile_launch

43 users (16% of affected users), 99 reports.

99 Android-only SIGSEGV crashes on the render thread inside vkCreateGraphicsPipelines via VkPipelineCache::Compile, almost all right after app_launch, spread over Adreno 6xx/7xx and some Mali-free Adreno 610/612/618 devices and Android 12 to 16. This looks like a Vulkan pipeline-cache or driver-version issue (driver string V@0502.0 is common). Check the pipeline cache load/compile at startup and whether a cached pipeline blob from an older driver is being reused.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. audio_voice_buffer_resume

33 users (12% of affected users), 53 reports.

53 audio-thread crashes (SIGSEGV or bad access) in VoiceBuffer::Read and AudioMixer::MixVoices, every one with app_background followed by app_foreground just before the crash. Affects Android (Galaxy A14, Redmi, Mali-G52 and others) and iOS. Check whether voice buffers or the mixer are freed or reset on background/foreground or audio focus and route changes while the audio callback still reads them.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 4. gamepad_disconnect_input

26 users (10% of affected users), 37 reports.

37 input-thread crashes in GamepadDevice::Poll, all with controller_disconnected as the last breadcrumb, after controller_connected earlier in the session. Affects iOS and Android players using controllers. Check whether the device object is freed on disconnect while the input thread still polls it, and add a null or liveness check.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. ios_oom_citadel

17 users (6% of affected users), 43 reports.

43 iOS OS-killed (memory pressure) events on 3GB-RAM devices (iPhone XR, iPhone SE 2nd gen, iPad 9th gen), almost all right after memory_warning and scene_load: Citadel_02. The stack top varies because the OS kill lands wherever the code was, so the cause is the memory footprint of Citadel_02 on low-RAM devices. Check Citadel_02 peak memory (assets, audio banks, particles) and whether memory warnings trigger an unload.

Rule: `{"exception_contains": "OOM"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 25 tool calls, 25.2s, $0.007. Stopped: finished.
