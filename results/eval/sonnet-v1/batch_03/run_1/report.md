# Crash triage report

500 reports from 326 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voicebuffer_read_after_foreground | 82 | 103 |
| 2 | navmesh_stack_overflow | 54 | 81 |
| 3 | texturecache_acquire_release | 50 | 81 |
| 4 | audiomixer_mixvoices | 46 | 48 |
| 5 | vk_out_of_date_unhandled | 32 | 43 |
| 6 | gamepad_poll_disconnect | 24 | 35 |
| 7 | store_purchase_complete | 21 | 30 |
| 8 | adreno_pipeline_compile | 13 | 21 |
| 9 | oom_kill | 8 | 17 |
| 10 | save_chunk_INV2 | 6 | 26 |

## 1. voicebuffer_read_after_foreground

82 users (25% of affected users), 103 reports.

Audio-thread null/invalid deref in VoiceBuffer::Read right after app_foreground, on both platforms. Likely voice buffers freed or reset during backgrounding while the audio thread keeps reading. Check the lifecycle/audio-focus handling.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. navmesh_stack_overflow

54 users (17% of affected users), 81 reports.

Stack overflow from recursion in NavMesh::ExpandNode on the AI thread, near harbour_02 checkpoints cp3-cp5. Mostly 2.4.0/2.4.1. Make the search iterative or cap its depth, and check the harbour_02 navmesh.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texturecache_acquire_release

50 users (15% of affected users), 81 reports.

TextureCache Acquire/Release crashes on the streaming thread after texture_quality_reduced events and memory warnings. This looks like a race or use-after-free when the cache evicts textures during a quality downgrade. Mostly 2.4.0, and canyon_03 chunk activation is involved.

Rule: `{"top_frame_contains": "TextureCache::"}`

## 4. audiomixer_mixvoices

46 users (14% of affected users), 48 reports.

AudioMixer::MixVoices crashes on the audio thread after app_foreground. It is probably related to the VoiceBuffer bug, with the same lifecycle trigger, and may share a root cause. Check the voice teardown on background.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 5. vk_out_of_date_unhandled

32 users (10% of affected users), 43 reports.

Android render thread asserts on an unhandled VK_ERROR_OUT_OF_DATE_KHR after an orientation change or split-screen resize. Recreate the swapchain on this result instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 6. gamepad_poll_disconnect

24 users (7% of affected users), 35 reports.

GamepadDevice::Poll on the input thread dereferences a stale device after controller_disconnected. Add a validity check or unregister the device on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 7. store_purchase_complete

21 users (6% of affected users), 30 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete after an IAP purchase starts. The callback probably fires after the screen is destroyed. Check the callback lifetime, with a null check or weak reference.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 8. adreno_pipeline_compile

13 users (4% of affected users), 21 reports.

Crash inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile. It happens only on Adreno driver V@0502.0, often at launch. Check the pipeline cache data and add a driver-version workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 9. oom_kill

8 users (2% of affected users), 17 reports.

The OS kills the app under memory pressure on low-RAM iOS devices (iPhone XR, SE 2, iPad 9), mostly around Citadel_02 after memory warnings. Reduce the memory footprint in that scene.

Rule: `{"exception_contains": "OOM_KILL"}`

## 10. save_chunk_INV2

6 users (2% of affected users), 26 reports.

The save serializer asserts on an unknown 'INV2' chunk after a cloud save download at launch. It hits only about 6 users, who crash repeatedly. A newer save format is probably being read by a build that doesn't know it. Make the parser skip unknown chunks.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 4 turns, 13 tool calls, 19.1s, $0.065. Stopped: finished.
