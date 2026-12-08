# Crash triage report

500 reports from 272 users, 6 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | texture_cache_canyon_streaming | 129 | 239 |
| 2 | android_vulkan_pipeline_compile | 43 | 99 |
| 3 | audio_voice_buffer_resume | 33 | 53 |
| 4 | gamepad_disconnect_poll | 26 | 37 |
| 5 | oom_citadel_low_ram | 17 | 43 |
| 6 | texture_mip_release_streaming | 13 | 14 |

## 1. texture_cache_canyon_streaming

129 users (47% of affected users), 239 reports.

TextureCache::Acquire faults (SIGSEGV/EXC_BAD_ACCESS) while activating Canyon_03 chunks c6-c8 under MaterialInstance::Bind, mostly on the main thread, often after a texture_quality_reduced event. It is the largest group (about 239 reports, 129 users) and is concentrated in app 2.4.0 on Android (Galaxy A14, OnePlus 9, Moto G Power) and iOS 18.5/26.1. Check the texture handle lifetime during chunk activation and whether quality downgrades run while chunks are still loading.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 2. android_vulkan_pipeline_compile

43 users (16% of affected users), 99 reports.

Android Adreno (and some Mali) Vulkan driver crashes inside vkCreateGraphicsPipelines when VkPipelineCache::Compile runs on the render thread at app_launch. It affects about 99 reports and 43 users, across app versions 2.3.2, 2.4.0 and 2.4.1. Check the pipeline cache loading and driver version handling (V@0502.0 drivers), and try a fallback when pipeline compilation fails or the cache is stale.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. audio_voice_buffer_resume

33 users (12% of affected users), 53 reports.

Audio-thread crashes in VoiceBuffer::Read and AudioMixer::MixVoices (via AudioMixer::Render and oboe/AudioToolbox) happen right after app_background then app_foreground. This suggests voice buffers are freed or invalidated during suspend or audio route change and then read on resume. Affects about 53 reports and 33 users, mostly Android (Galaxy A14, Redmi Note 10, Mali-G52). Check the audio focus and session teardown on background/foreground.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 4. gamepad_disconnect_poll

26 users (10% of affected users), 37 reports.

GamepadDevice::Poll on the input thread dereferences a stale device pointer after a controller_disconnected event. It affects 37 reports and 26 users across iOS and Android, on all app versions. Check the device list lifetime and null-guard the poll path when a controller is removed.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. oom_citadel_low_ram

17 users (6% of affected users), 43 reports.

The OS kills 3 GB iOS devices (iPhone XR, iPhone SE 2nd gen, iPad 9th gen) under memory pressure, almost always right after memory_warning and scene_load Citadel_02. Check the memory budget for Citadel_02 on 3 GB devices, including asset loading, particles, and audio banks, and consider lowering quality tiers for these devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 6. texture_mip_release_streaming

13 users (5% of affected users), 14 reports.

TextureCache::Release, called from MipStreamer::UploadNextMip on the streaming thread, faults after memory_warning and texture quality downgrades (high->medium or medium->low). It is likely a race between mip eviction and upload under memory pressure. Affects 14 reports and 13 users, and is closely related to the Acquire path, so check them together.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 6 turns, 15 tool calls, 20.0s, $0.004. Stopped: finished.
