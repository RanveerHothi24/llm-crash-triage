# Crash triage report

500 reports from 251 users, 8 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_low_ram_oom | 44 | 85 |
| 2 | navmesh_stack_overflow | 38 | 59 |
| 3 | save_load_assert | 32 | 159 |
| 4 | gamepad_poll_disconnect | 29 | 46 |
| 5 | swapchain_assert_resize | 26 | 37 |
| 6 | audio_voice_use_after_free | 23 | 32 |
| 7 | adreno_vk_pipeline_compile | 15 | 28 |
| 8 | levelstream_texture_acquire | 14 | 24 |

## 1. ios_low_ram_oom

44 users (18% of affected users), 85 reports.

The OS kills the app under memory pressure on 3GB iOS devices (iPhone XR, SE 2, iPad 9). The kills follow memory_warning events or a Citadel_02 scene load, and the top frame is arbitrary. Cut memory in Citadel_02 and on the texture, audio and particle paths, and release memory on warnings.

Rule: `{"exception_contains": "OOM_KILL"}`

## 2. navmesh_stack_overflow

38 users (15% of affected users), 59 reports.

NavMesh::ExpandNode recurses until it hits the stack guard page. It happens on Harbour_02 after checkpoints cp3–cp5, on both platforms, on background threads. Check for a missing visited-set or depth limit, or make the search iterative.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. save_load_assert

32 users (13% of affected users), 159 reports.

SaveSerializer::ReadChunk asserts right after cloud_save_downloaded, with the menu open. It hits many devices on 2.4.0 and 2.4.1, on both platforms. Check cloud save format or version validation and handle corrupt or new-format chunks without asserting.

Rule: `{"top_frame_contains": "Assert::Fail", "breadcrumb_contains": "cloud_save_downloaded"}`

## 4. gamepad_poll_disconnect

29 users (12% of affected users), 46 reports.

GamepadDevice::Poll on the input thread dereferences an invalid pointer right after controller_disconnected. This looks like a race or use-after-free on device removal. Check the device lifetime and locking in InputRouter.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. swapchain_assert_resize

26 users (10% of affected users), 37 reports.

VkRenderer::Present and RecreateSwapchain assert after orientation changes or split-screen resizes. It is Android-only, mostly on Mali GPUs. Check swapchain recreation handling when the surface size changes.

Rule: `{"top_frame_contains": "Assert::Fail", "any_of": [{"frame_contains": "VkRenderer"}, {"breadcrumb_contains": "orientation_changed"}, {"breadcrumb_contains": "window_resized"}]}`

## 6. audio_voice_use_after_free

23 users (9% of affected users), 32 reports.

VoiceBuffer::Read and AudioMixer::MixVoices fault on the audio thread right after app_foreground. This suggests audio voices are freed or the stream is restarted while the mixer still reads them. Check how audio state is torn down on background and resume, and on audio focus or route changes.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer"}, {"top_frame_contains": "AudioMixer"}]}`

## 7. adreno_vk_pipeline_compile

15 users (6% of affected users), 28 reports.

vkCreateGraphicsPipelines crashes inside the Adreno Vulkan driver during VkPipelineCache::Compile. It is Android-only, on Adreno GPUs, usually near app launch. Check for a corrupt or stale pipeline cache blob and add a driver-version guard or cache invalidation.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. levelstream_texture_acquire

14 users (6% of affected users), 24 reports.

TextureCache::Acquire dereferences an invalid pointer via MaterialInstance::Bind during LevelStreamer chunk activation in Canyon_03 (chunks c6–c8). It is only on 2.4.0, on both platforms. Check for a texture released or evicted before the bind, and whether 2.4.1 fixed it.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 15 tool calls, 22.1s, $0.088. Stopped: finished.
