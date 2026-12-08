# Crash triage report

500 reports from 326 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voicebuffer_read_after_foreground | 82 | 103 |
| 2 | navmesh_stack_overflow | 54 | 81 |
| 3 | texturecache_acquire | 50 | 81 |
| 4 | mixvoices | 46 | 48 |
| 5 | vk_out_of_date_unhandled | 32 | 43 |
| 6 | gamepad_poll_disconnect | 24 | 35 |
| 7 | store_purchase_complete | 21 | 30 |
| 8 | vkpipelinecache_adreno_driver | 13 | 21 |
| 9 | oom_kill | 8 | 17 |
| 10 | save_chunk_INV2 | 6 | 26 |

## 1. voicebuffer_read_after_foreground

82 users (25% of affected users), 103 reports.

Audio-thread null/dangling deref in VoiceBuffer::Read right after app_background→app_foreground, on both platforms. Likely voice buffers freed or reset on background while audio thread keeps reading. Check lifecycle/audio-focus handling. It may share a root cause with the mixvoices group.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. navmesh_stack_overflow

54 users (17% of affected users), 81 reports.

Stack overflow from deep recursion in NavMesh::ExpandNode on the AI thread, around harbour_02 checkpoints cp3–cp5. Mostly 2.4.x. Make the expansion iterative or add a depth limit, and check the harbour_02 navmesh.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texturecache_acquire

50 users (15% of affected users), 81 reports.

TextureCache Acquire/Release touches freed textures on the streaming thread after texture_quality_reduced events and memory warnings, also canyon_03 chunk activation. Likely a race between quality downgrade eviction and acquire. Mostly 2.4.0.

Rule: `{"top_frame_contains": "TextureCache"}`

## 4. mixvoices

46 users (14% of affected users), 48 reports.

Audio-thread invalid memory access in AudioMixer::MixVoices after app foreground. It looks like the same background/foreground audio lifecycle problem as VoiceBuffer::Read. Check voice teardown and restore on resume.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 5. vk_out_of_date_unhandled

32 users (10% of affected users), 43 reports.

Android Vulkan on Mali GPUs asserts on VK_ERROR_OUT_OF_DATE_KHR after orientation change or split-screen resize. The swapchain isn't recreated. Handle OUT_OF_DATE/SUBOPTIMAL by recreating the swapchain.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 6. gamepad_poll_disconnect

24 users (7% of affected users), 35 reports.

GamepadDevice::Poll on the input thread crashes after controller_disconnected. The device object is used after it is removed. Guard polling against disconnected devices.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 7. store_purchase_complete

21 users (6% of affected users), 30 reports.

Main-thread invalid access in StoreScreen::OnPurchaseComplete after an IAP purchase starts. The callback likely fires after the screen is destroyed. Check callback lifetime and cancel or guard it.

Rule: `{"top_frame_contains": "StoreScreen"}`

## 8. vkpipelinecache_adreno_driver

13 users (4% of affected users), 21 reports.

Crash inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile. All reports are on Adreno driver V@0502.0, often at launch. Suspect a stale or corrupt pipeline cache blob. Validate or invalidate the cache and consider a driver-version workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. oom_kill

8 users (2% of affected users), 17 reports.

iOS OOM kills on low-RAM devices (iPhone XR, SE 2, 3GB or less), often after memory warnings or loading Citadel_02. Reduce memory footprint on those devices. The top frames vary because they are only incidental.

Rule: `{"exception_contains": "OOM_KILL"}`

## 10. save_chunk_INV2

6 users (2% of affected users), 26 reports.

Save serializer asserts on unknown chunk 'INV2' after a cloud save download at launch. It affects few users (6) but they crash repeatedly. A newer-format save was likely downloaded by an older or incompatible build. Skip unknown chunks instead of asserting.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 4 turns, 13 tool calls, 20.5s, $0.058. Stopped: finished.
