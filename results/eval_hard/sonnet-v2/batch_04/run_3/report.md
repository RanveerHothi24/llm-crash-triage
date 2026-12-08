# Crash triage report

500 reports from 251 users, 8 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_low_ram_oom | 44 | 85 |
| 2 | navmesh_stack_overflow | 38 | 59 |
| 3 | save_chunk_assert | 32 | 159 |
| 4 | gamepad_poll_disconnect | 29 | 46 |
| 5 | vk_swapchain_assert | 26 | 37 |
| 6 | audio_voice_race | 23 | 32 |
| 7 | adreno_pipeline_compile | 15 | 28 |
| 8 | canyon_chunk_texture_null | 14 | 24 |

## 1. ios_low_ram_oom

44 users (18% of affected users), 85 reports.

OS memory-pressure kills on 3GB iOS devices (iPhone XR, SE 2, iPad 9). They follow memory warnings and Citadel_02 scene loads, and the stacks are scattered. Reduce memory use in Citadel_02 and on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 2. navmesh_stack_overflow

38 users (15% of affected users), 59 reports.

Stack overflow from deep recursion in NavMesh::ExpandNode in Harbour_02 after checkpoints cp3 to cp5. It affects both platforms. Make the search iterative or bound its depth, and check the Harbour_02 navmesh data.

Rule: `{"frame_contains": "NavMesh::ExpandNode"}`

## 3. save_chunk_assert

32 users (13% of affected users), 159 reports.

Assertion in SaveSerializer::ReadChunk on main thread right after a cloud save download, at the main menu. Hits iOS and Android on 2.4.x. Check the cloud save format or chunk validation, and whether corrupt or new-version saves are being read.

Rule: `{"top_frame_contains": "Assert::Fail", "last_breadcrumb_contains": "menu_open"}`

## 4. gamepad_poll_disconnect

29 users (12% of affected users), 46 reports.

The input thread crashes in GamepadDevice::Poll right after a controller disconnects, which points to use-after-free or a race on device removal. It affects both platforms. Check device lifetime and locking in InputRouter.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. vk_swapchain_assert

26 users (10% of affected users), 37 reports.

Android Mali devices assert in VkRenderer::Present or RecreateSwapchain after orientation change or split-screen resize. It happens on render threads. Check swapchain recreation and surface-size handling.

Rule: `{"top_frame_contains": "Assert::Fail", "platform": ["android"], "any_of": [{"last_breadcrumb_contains": "orientation_changed"}, {"last_breadcrumb_contains": "window_resized"}]}`

## 6. audio_voice_race

23 users (9% of affected users), 32 reports.

Crashes in VoiceBuffer::Read or AudioMixer::MixVoices on the audio thread right after the app returns to the foreground. This suggests voice buffers are released on background or audio-focus loss while the mixer still reads them. Check the audio resume path.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 7. adreno_pipeline_compile

15 users (6% of affected users), 28 reports.

SIGSEGV inside the Adreno Vulkan driver (version 0502.0) in vkCreateGraphicsPipelines, called from VkPipelineCache::Compile. It often happens at launch. Check the pipeline cache data and driver workarounds for this driver version.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. canyon_chunk_texture_null

14 users (6% of affected users), 24 reports.

Bad-address crash in TextureCache::Acquire while activating Canyon_03 chunks c6 to c8. It affects 2.4.0 only on both platforms, so it may be fixed in 2.4.1. Check texture lifetime during chunk streaming.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 17 tool calls, 23.4s, $0.082. Stopped: finished.
