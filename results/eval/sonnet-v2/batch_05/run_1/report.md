# Crash triage report

500 reports from 272 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | canyon_chunk_texture_acquire | 90 | 184 |
| 2 | texture_quality_reduction_race | 48 | 69 |
| 3 | vk_pipeline_compile_adreno | 43 | 99 |
| 4 | audio_mixer_after_background | 33 | 53 |
| 5 | gamepad_poll_disconnect | 26 | 37 |
| 6 | ios_low_ram_oom | 17 | 43 |

## 1. canyon_chunk_texture_acquire

90 users (33% of affected users), 184 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk on Canyon_03 chunks c6-c8. It is only in 2.4.0 and hits both platforms (184 reports). Check the 2.4.0 changes to Canyon_03 chunk materials and texture lifetime.

Rule: `{"top_frame_contains": "TextureCache", "last_breadcrumb_contains": "chunk_activate"}`

## 2. texture_quality_reduction_race

48 users (18% of affected users), 69 reports.

Streaming-thread crash in TextureCache Acquire/Release called from MipStreamer::UploadNextMip. It follows a memory_warning and texture_quality_reduced breadcrumb. Likely a race between the quality downgrade freeing textures and the mip uploader still using them. Check the locking around the downgrade.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 3. vk_pipeline_compile_adreno

43 users (16% of affected users), 99 reports.

Render-thread SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) called from VkPipelineCache::Compile. It is Android only on Adreno GPUs, often right after app_launch, and present in all versions. Check the pipeline cache data and shader state passed to the driver, and consider a fallback or a driver-version workaround.

Rule: `{"top_frame_contains": "VkPipelineCache"}`

## 4. audio_mixer_after_background

33 users (12% of affected users), 53 reports.

Audio-thread crash in VoiceBuffer::Read or AudioMixer::MixVoices right after app_background then app_foreground. It affects both platforms and all versions. Voices or buffers are probably released on background while the audio callback keeps running. Check the pause/resume synchronization.

Rule: `{"thread": ["audio"]}`

## 5. gamepad_poll_disconnect

26 users (10% of affected users), 37 reports.

Input-thread crash in GamepadDevice::Poll straight after controller_disconnected. Polling a device that has been destroyed is the likely cause. Affects both platforms and all versions. Check device lifetime handling against the disconnect callback.

Rule: `{"top_frame_contains": "GamepadDevice"}`

## 6. ios_low_ram_oom

17 users (6% of affected users), 43 reports.

The OS kills the app under memory pressure on 3GB iOS devices (iPhone XR, SE 2, iPad 9). It follows memory_warning events, often after loading Citadel_02, and is worse in 2.4.1. The stacks are arbitrary. Reduce the memory footprint of Citadel_02 and of 2.4.1 on low-RAM devices.

Rule: `{"exception_contains": "OOM"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 17 tool calls, 17.7s, $0.096. Stopped: finished.
