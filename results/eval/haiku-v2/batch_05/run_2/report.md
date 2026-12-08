# Crash triage report

500 reports from 272 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_acquire | 97 | 191 |
| 2 | streaming_mip_texture_after_pressure | 48 | 69 |
| 3 | vulkan_pipeline_compile_launch | 43 | 99 |
| 4 | audio_voice_read_on_foreground | 33 | 53 |
| 5 | gamepad_disconnect_input_poll | 26 | 37 |
| 6 | ios_low_ram_memory_kill_citadel | 17 | 36 |

## 1. canyon_chunk_texture_acquire

97 users (36% of affected users), 191 reports.

Main-thread crashes (SIGSEGV/EXC_BAD_ACCESS) in TextureCache::Acquire > MaterialInstance::Bind > LevelStreamer::ActivateChunk, almost all right after chunk_activate of Canyon_03 chunks c6–c8 on app 2.4.0, across iOS 18.5/26.1 and Android 13–16 with mixed RAM sizes. Likely a texture or material reference that is unmapped or freed when the canyon chunk streams in. Check the chunk activation path for Canyon_03 and the texture handle lifetime in MaterialInstance::Bind first; 7 of its reports are OOM kills that were assigned here first.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "thread": ["main"]}`

## 2. streaming_mip_texture_after_pressure

48 users (18% of affected users), 69 reports.

Streaming-thread crashes in MipStreamer::UploadNextMip (via TextureCache::Acquire or TextureCache::Release) that follow a memory_warning and a texture_quality_reduced step (high->medium or medium->low). Affects Android mostly (Galaxy A14, OnePlus 9, Moto G Power) and some iOS devices. Likely a race between the quality downgrade and in-flight mip uploads that frees or unmaps textures still in use. Check the texture downgrade path against the streaming thread's upload queue.

Rule: `{"frame_contains": "MipStreamer::UploadNextMip"}`

## 3. vulkan_pipeline_compile_launch

43 users (16% of affected users), 99 reports.

Android-only SIGSEGV on the render thread inside vkCreateGraphicsPipelines via VkPipelineCache::Compile, mostly right after app_launch. Concentrated on Adreno GPUs (730, 610, 618, 612, 660) with Vulkan driver V@0502.0, spanning app versions 2.3.2–2.4.1 and Android 12–16. Likely a driver crash in pipeline creation or a pipeline cache that is incompatible with this driver build. Check the pipeline cache load/compile path and test on Adreno V@0502.0.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. audio_voice_read_on_foreground

33 users (12% of affected users), 53 reports.

Audio-thread crashes (VoiceBuffer::Read or AudioMixer::MixVoices via AudioToolbox RemoteIO or oboe) right after app_background then app_foreground, sometimes with audio_focus_lost or route changes. Affects both Android (Galaxy A14, Redmi Note 10, Mali-G52) and iOS, across all app versions. Likely a voice buffer or audio stream that is torn down or invalidated while the app is suspended and used again on resume. Check the audio resume and focus-change handling.

Rule: `{"thread": ["audio"], "last_breadcrumb_contains": "app_foreground"}`

## 5. gamepad_disconnect_input_poll

26 users (10% of affected users), 37 reports.

Input-thread crashes in GamepadDevice::Poll > InputRouter::Dispatch, always right after controller_disconnected, on iOS and Android across app versions. Likely a stale gamepad device pointer that is polled after the controller is removed. Check that device handles are cleared or revalidated on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. ios_low_ram_memory_kill_citadel

17 users (6% of affected users), 36 reports.

iOS OOM kills (Process terminated under memory pressure) on devices with 3 GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen; A12/A13 GPUs). Almost always a memory_warning followed by scene_load of Citadel_02, with the top frame varying (LevelStreamer::Tick, PhysicsWorld::Step, ParticleSystem::Update, UIRenderer::DrawBatch, AudioBank::Load), so the stack is not the cause. Check Citadel_02 peak memory budget and asset loading on low-RAM iOS devices.

Rule: `{"exception_contains": "OOM"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 20 tool calls, 25.9s, $0.005. Stopped: finished.
