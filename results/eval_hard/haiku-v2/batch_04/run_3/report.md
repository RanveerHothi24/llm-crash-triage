# Crash triage report

500 reports from 251 users, 9 groups, 0 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_oom_citadel_02 | 44 | 85 |
| 2 | navmesh_harbour_stack_overflow | 38 | 59 |
| 3 | save_serializer_assert | 32 | 159 |
| 4 | main_thread_service_null_deref | 30 | 30 |
| 5 | gamepad_poll_disconnect | 29 | 46 |
| 6 | vk_renderer_swapchain_assert | 26 | 37 |
| 7 | audio_voice_buffer_bg | 23 | 32 |
| 8 | adreno_pipeline_cache_compile | 15 | 28 |
| 9 | canyon_03_texture_chunk | 14 | 24 |

## 1. ios_oom_citadel_02

44 users (18% of affected users), 85 reports.

85 iOS reports (about 44 users) where the OS kills the process under memory pressure. Every one is on a device with 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, iPhone 11 class GPUs), during scene_load Citadel_02 after memory_warning events. The crash stacks land in random places, so reduce peak memory on Citadel_02 (audio banks, textures, particles, physics) for low-RAM devices first.

Rule: `{"message_contains": "Process terminated by the OS"}`

## 2. navmesh_harbour_stack_overflow

38 users (15% of affected users), 59 reports.

59 reports (about 38 users, both platforms) of stack guard page hits in NavMesh::ExpandNode, always after a checkpoint on Harbour_02 (cp3 to cp5). The node expansion is probably recursing without bound or without a visited set, overflowing the stack. Check the NavMesh::ExpandNode recursion and its termination condition on Harbour_02.

Rule: `{"message_contains": "Stack guard page"}`

## 3. save_serializer_assert

32 users (13% of affected users), 159 reports.

159 reports (about 32 users, iOS and Android, app 2.4.0 and 2.4.1). SaveSerializer::ReadChunk fails an assert on the main thread right after cloud_save_downloaded, when the player opens the menu, so the crash is likely a cloud save written by a newer or different format or a corrupt download. Check the save chunk validation and the cloud save version handling first.

Rule: `{"message_contains": "Assertion failed", "frame_contains": "SaveSerializer"}`

## 4. main_thread_service_null_deref

30 users (12% of affected users), 30 reports.

30 main-thread reports (about 30 users, both platforms) with scattered crashes in ReplayRecorder::Flush, LeaderboardView, FontAtlas, Telemetry, PhotoMode, AdBridge, Achievements and JsonReader. These are a heterogeneous set that is probably a shared null or stale pointer in UI and service code, but the link is weak. Triage each frame separately and check for shared state torn down on menu or scene changes.

Rule: `{"any_of": [{"top_frame_contains": "ReplayRecorder"}, {"top_frame_contains": "PhotoMode::Capture"}, {"top_frame_contains": "Telemetry::Enqueue"}, {"top_frame_contains": "LeaderboardView"}, {"top_frame_contains": "AchievementService"}, {"top_frame_contains": "AdBridge"}, {"top_frame_contains": "FontAtlas"}, {"top_frame_contains": "JsonReader"}, {"top_frame_contains": "HapticsDriver"}]}`

## 5. gamepad_poll_disconnect

29 users (12% of affected users), 46 reports.

46 reports (about 29 users, 33 Android and 13 iOS) where GamepadDevice::Poll crashes on the input thread right after controller_disconnected. Likely a stale or freed gamepad object is still polled after the disconnect. Check the disconnect teardown and the input thread's device list, and test with controllers unplugged mid-game.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. vk_renderer_swapchain_assert

26 users (10% of affected users), 37 reports.

37 Android-only reports (about 26 users) on Mali GPUs, mostly Galaxy A14, Pixel 6 and Galaxy S10. Assert::Fail fires in VkRenderer::Present or RecreateSwapchain after orientation_changed or window_resized to split screen, so the swapchain is likely not rebuilt correctly on resize. Check the swapchain recreate path and the split-screen handling.

Rule: `{"message_contains": "Assertion failed", "frame_contains": "VkRenderer"}`

## 7. audio_voice_buffer_bg

23 users (9% of affected users), 32 reports.

32 reports (about 23 users, both platforms) where the audio mix callback crashes in VoiceBuffer::Read or AudioMixer::MixVoices, almost always right after app_background then app_foreground, sometimes with audio_focus_lost or audio route changes. Likely a voice buffer freed or invalidated when the app is backgrounded or the audio session is reset. Check audio session interruption and resume handling and the voice buffer lifetime.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 8. adreno_pipeline_cache_compile

15 users (6% of affected users), 28 reports.

28 Android reports (about 15 users) on Adreno 6xx GPUs with driver build V@0502.0, crashing in vkCreateGraphicsPipelines via VkPipelineCache::Compile, mostly right after app_launch. Likely a driver bug triggered by pipeline cache compile at startup on this driver version. Check the pipeline cache loading and compile path and consider a fallback for this driver.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. canyon_03_texture_chunk

14 users (6% of affected users), 24 reports.

24 reports (about 14 users, both platforms, app 2.4.0 only) where TextureCache::Acquire dereferences a bad pointer while streaming Canyon_03 chunks c6 to c8. A material or texture is probably released while the chunk is still activating. Check chunk activation and texture lifetime in LevelStreamer for Canyon_03.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "breadcrumb_contains": "chunk_activate: canyon_03"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 9 turns, 31 tool calls, 31.3s, $0.009. Stopped: finished.
