# Crash triage report

500 reports from 251 users, 8 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | ios_oom_lowram | 44 | 85 |
| 2 | navmesh_stack_overflow | 38 | 59 |
| 3 | save_chunk_assert | 32 | 159 |
| 4 | gamepad_poll_disconnect | 29 | 46 |
| 5 | swapchain_assert_android | 26 | 37 |
| 6 | voice_buffer_audio | 23 | 32 |
| 7 | vk_pipeline_compile_adreno | 15 | 28 |
| 8 | canyon_chunk_texture_null | 14 | 24 |

## 1. ios_oom_lowram

44 users (18% of affected users), 85 reports.

OS memory-pressure kills on 3GB iOS devices (XR, SE2, iPad 9). They follow memory warnings, often after Citadel_02 loads. The stacks are incidental. Reduce the memory footprint of that scene.

Rule: `{"exception_contains": "OOM_KILL"}`

## 2. navmesh_stack_overflow

38 users (15% of affected users), 59 reports.

Stack overflow from recursive NavMesh::ExpandNode after Harbour_02 checkpoints 3-5, on both platforms. Make the search iterative or bound its depth.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. save_chunk_assert

32 users (13% of affected users), 159 reports.

SaveSerializer::ReadChunk assertion on main thread after cloud_save_downloaded, at the main menu, on both platforms in 2.4.0/2.4.1. Likely a corrupt or new-format cloud save. Check the chunk validation and the save schema change.

Rule: `{"message_contains": "Assertion failed", "breadcrumb_contains": "cloud_save_downloaded"}`

## 4. gamepad_poll_disconnect

29 users (12% of affected users), 46 reports.

Invalid memory access in GamepadDevice::Poll right after controller_disconnected. Likely use-after-free of the device object. Check the disconnect lifecycle and polling thread.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. swapchain_assert_android

26 users (10% of affected users), 37 reports.

Android Mali devices abort in VkRenderer::Present/RecreateSwapchain after orientation change or split-screen resize. Check the swapchain recreate handling and the out-of-date/suboptimal result path.

Rule: `{"message_contains": "Assertion failed", "frame_contains": "VkRenderer"}`

## 6. voice_buffer_audio

23 users (9% of affected users), 32 reports.

Crashes in VoiceBuffer::Read and AudioMixer::MixVoices on audio threads, right after app_foreground following a background. Likely a voice buffer released while the app was backgrounded or audio focus was lost. Check the audio resume path.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 7. vk_pipeline_compile_adreno

15 users (6% of affected users), 28 reports.

SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile. It is Adreno-only, often at launch. Check the pipeline cache data and driver version handling.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. canyon_chunk_texture_null

14 users (6% of affected users), 24 reports.

Bad access in TextureCache::Acquire from MaterialInstance::Bind during LevelStreamer::ActivateChunk in Canyon_03 chunks 6-8. Likely a texture evicted or not loaded when a chunk activates. Check the streaming and cache eviction ordering.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 16 tool calls, 19.3s, $0.084. Stopped: finished.
