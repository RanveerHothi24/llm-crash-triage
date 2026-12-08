# Crash triage report

500 reports from 251 users, 8 groups, 0 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | save_chunk_assert | 58 | 196 |
| 2 | oom_low_ram_ios | 44 | 85 |
| 3 | navmesh_expand_overflow | 38 | 59 |
| 4 | main_thread_scattered_deref | 30 | 30 |
| 5 | gamepad_poll_controller_disconnect | 29 | 46 |
| 6 | audio_voice_mix_background | 23 | 32 |
| 7 | vulkan_pipeline_compile | 15 | 28 |
| 8 | canyon_03_texture_chunk | 14 | 24 |

## 1. save_chunk_assert

58 users (23% of affected users), 196 reports.

196 reports (58 users, both platforms, all app versions). Every crash is Assert::Fail raised from SaveSerializer::ReadChunk on the main thread, right after cloud_save_downloaded during menu_open or app launch, so a downloaded cloud save chunk is failing validation. Check the cloud save format/version handling and what the chunk-read assertion expects, and test with a save written by 2.4.x that syncs across devices.

Rule: `{"message_contains": "Assertion failed"}`

## 2. oom_low_ram_ios

44 users (18% of affected users), 85 reports.

85 reports (44 users), all iOS OOM_KILL on devices with 3 GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12/A13 GPUs), mostly on iOS 26.1 and 18.5. Most land during scene_load Citadel_02 after a memory_warning, and the top frame varies because the OS kill can happen anywhere. Check peak memory in Citadel_02 (textures, audio banks, particles, physics) and reduce the working set or add per-device quality tiers for low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 3. navmesh_expand_overflow

38 users (15% of affected users), 59 reports.

59 reports (38 users, iOS and Android), stack overflow or guard page hit in recursive NavMesh::ExpandNode. Every crash happens on Harbour_02 after checkpoint_reached harbour_02_cp3 to cp5, on background threads. Check whether ExpandNode recursion is unbounded or whether the node graph has a cycle at those checkpoints, and convert it to an iterative search with a visited set.

Rule: `{"frame_contains": "NavMesh::ExpandNode"}`

## 4. main_thread_scattered_deref

30 users (12% of affected users), 30 reports.

30 reports (30 users), a catch-all of main-thread null or invalid dereferences spread across ReplayRecorder::Flush, LeaderboardView::Refresh, FontAtlas::Glyph, Telemetry::Enqueue, PhotoMode::Capture, AchievementService::Sync and others, with no shared trigger. These are probably several small, unrelated bugs, each with only a few reports. Triage them individually, starting with ReplayRecorder::Flush (7 reports).

Rule: `{"thread": ["main"], "frame_contains": "Engine::RunFrame"}`

## 5. gamepad_poll_controller_disconnect

29 users (12% of affected users), 46 reports.

46 reports (29 users, mostly Android plus some iOS), null or invalid dereference in GamepadDevice::Poll on the input thread (Thread-N), always right after controller_disconnected. The device object is likely freed or invalidated during disconnect while the poll thread still holds it. Check disconnect and poll synchronization, and test unplugging a controller mid-match on Android.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. audio_voice_mix_background

23 users (9% of affected users), 32 reports.

32 reports (23 users, both platforms, all versions), invalid access in VoiceBuffer::Read or AudioMixer::MixVoices on the audio thread, always right after app_background then app_foreground. Audio focus or route change on return from background likely frees or resizes voice buffers still in use by the mixer. Check audio session interruption handling and voice buffer lifetime, and test background and foreground cycles with audio playing.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 7. vulkan_pipeline_compile

15 users (6% of affected users), 28 reports.

28 reports (15 users), all Android, SIGSEGV inside VkPipelineCache::Compile in the vulkan.adreno driver, all on Adreno driver build V@0502.0 across 600-series GPUs. Mostly seen at app_launch. Check the pipeline cache load path and consider a workaround or minimum-driver gate for that Adreno driver build, and report the driver bug to Qualcomm.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. canyon_03_texture_chunk

14 users (6% of affected users), 24 reports.

24 reports (14 users), main thread invalid access in TextureCache::Acquire > MaterialInstance::Bind > LevelStreamer::ActivateChunk, all on app 2.4.0 and all in Canyon_03 after chunk_activate canyon_03_c6 to c8. A texture referenced by a streamed chunk is probably evicted or not yet loaded when the chunk activates. Check chunk streaming and texture lifetime for canyon_03 chunks 6 to 8.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 9 turns, 22 tool calls, 27.4s, $0.008. Stopped: finished.
