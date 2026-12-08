# Crash triage report

500 reports from 251 users, 9 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | os_memory_kill | 44 | 85 |
| 2 | navmesh_stack_overflow | 38 | 59 |
| 3 | save_deserialize_assert | 32 | 159 |
| 4 | vk_swapchain_assert | 26 | 37 |
| 5 | audio_voice_mixer_crash | 23 | 32 |
| 6 | android_gamepad_poll_segv | 21 | 33 |
| 7 | adreno_pipeline_compile_segv | 15 | 28 |
| 8 | canyon03_chunk_texture_crash | 14 | 24 |
| 9 | ios_gamepad_poll_bad_access | 8 | 13 |

## 1. os_memory_kill

44 users (18% of affected users), 85 reports.

iOS jetsam kills ("terminated by the OS under memory pressure") on 3GB-RAM devices (iPhone XR, SE 2nd gen, iPad 9th gen, A12/A13 GPUs), almost always after memory_warning and during scene_load Citadel_02 (85 reports). The stack is incidental, since the OS killed the process wherever it was. Check Citadel_02 peak memory (textures, audio banks, particles) and whether assets are unloaded on memory warnings.

Rule: `{"exception_contains": "OOM_KILL"}`

## 2. navmesh_stack_overflow

38 users (15% of affected users), 59 reports.

NavMesh::ExpandNode recurses until the stack guard page is hit ("Stack guard page hit", stack overflow or SEGV_ACCERR) on Harbour_02 at checkpoints 3 to 5, on both platforms (59 reports). Likely unbounded or very deep recursion in the navmesh expansion on large graphs. Check for an iterative rewrite or a depth limit, and reproduce on Harbour_02 from checkpoint 3.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. save_deserialize_assert

32 users (13% of affected users), 159 reports.

SaveSerializer::ReadChunk trips an assertion right after cloud_save_downloaded at menu open, on both iOS and Android, across app versions 2.4.0 and 2.4.1 (159 reports, about 32 users). Likely a corrupt or version-mismatched cloud save chunk being parsed without validation. Check the save format versioning and what the cloud save download writes, and test with a save from a different build.

Rule: `{"message_contains": "Assertion failed", "frame_contains": "SaveSerializer"}`

## 4. vk_swapchain_assert

26 users (10% of affected users), 37 reports.

On Android, VkRenderer::Present or RecreateSwapchain fails an assertion after orientation_changed or window_resized to split screen (37 reports, Mali GPUs, mostly Galaxy A14, Pixel 6 and Galaxy S10). Likely the swapchain is not rebuilt with the new surface size before presenting. Check the orientation and split-screen handling in the swapchain recreate path.

Rule: `{"message_contains": "Assertion failed", "frame_contains": "VkRenderer"}`

## 5. audio_voice_mixer_crash

23 users (9% of affected users), 32 reports.

The audio mixer reads a freed voice buffer in VoiceBuffer::Read or AudioMixer::MixVoices after app_background and app_foreground, on Android (oboe callback) and iOS (AURemoteIO) (32 reports, mostly 4GB-class devices). Likely voice buffers are freed on background or audio focus loss while the mixer still runs. Check the audio teardown and resume path, including audio_focus_lost and audio_route_changed.

Rule: `{"frame_contains": "AudioMixer::MixVoices"}`

## 6. android_gamepad_poll_segv

21 users (8% of affected users), 33 reports.

Android GamepadDevice::Poll on the input thread faults (SEGV_MAPERR) right after controller_disconnected, across many Android devices and OS versions (33 reports). Likely a device pointer used after the controller is removed, with no null or liveness check. Check the disconnect path and the input thread's access to the device list, and test by unplugging a controller mid-game.

Rule: `{"top_frame_contains": "GamepadDevice::Poll", "platform": ["android"]}`

## 7. adreno_pipeline_compile_segv

15 users (6% of affected users), 28 reports.

Vulkan pipeline cache compile crashes inside the Adreno driver (vkCreateGraphicsPipelines) at app launch on Android, mostly Adreno 610/612/618 on driver 0502.0 with 4GB-class RAM (28 reports). Likely a driver bug triggered by a pipeline cache created by another driver or build, or by a cache load on launch. Check whether the cache is versioned by driver and GPU, and try clearing the cache on affected devices.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. canyon03_chunk_texture_crash

14 users (6% of affected users), 24 reports.

Streaming chunks c6 to c8 of Canyon_03 dereference an unloaded or freed texture in TextureCache::Acquire, via MaterialInstance::Bind and LevelStreamer::ActivateChunk (24 reports, both platforms, app 2.4.0 only). Likely a race between chunk activation and texture eviction. Check the texture lifetime when chunks stream in on Canyon_03.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "breadcrumb_contains": "canyon_03"}`

## 9. ios_gamepad_poll_bad_access

8 users (3% of affected users), 13 reports.

The same GamepadDevice::Poll crash on iOS, with EXC_BAD_ACCESS after controller_disconnected on the input thread (13 reports). Probably the same race as the Android group, so check it together with that fix. Check the disconnect path and the input thread's device access.

Rule: `{"top_frame_contains": "GamepadDevice::Poll", "platform": ["ios"]}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 23 tool calls, 25.4s, $0.009. Stopped: finished.
