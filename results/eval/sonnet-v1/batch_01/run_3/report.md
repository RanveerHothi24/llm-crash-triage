# Crash triage report

500 reports from 296 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voicebuffer_read_after_foreground | 86 | 105 |
| 2 | audiomixer_mixvoices | 45 | 52 |
| 3 | pipeline_cache_compile | 40 | 84 |
| 4 | oom_kill | 30 | 58 |
| 5 | store_purchase_complete | 24 | 37 |
| 6 | navmesh_stack_overflow | 22 | 31 |
| 7 | vk_out_of_date_unhandled | 19 | 27 |
| 8 | gamepad_poll_disconnect | 16 | 24 |
| 9 | texturecache_acquire | 13 | 22 |
| 10 | save_chunk_INV2 | 10 | 45 |

## 1. voicebuffer_read_after_foreground

86 users (29% of affected users), 105 reports.

Audio thread reads an invalid VoiceBuffer after app background→foreground. Hits both platforms and all versions. Check voice buffer lifetime on audio session resume.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. audiomixer_mixvoices

45 users (15% of affected users), 52 reports.

Audio mixer dereferences bad voice pointers after foreground, often with audio route or interruption events. Likely related to the VoiceBuffer bug, so check for a shared teardown/resume race.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 3. pipeline_cache_compile

40 users (14% of affected users), 84 reports.

Android Adreno devices crash with SIGSEGV in VkPipelineCache::Compile on the render thread, often at app launch. Check the pipeline cache blob and driver compatibility.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. oom_kill

30 users (10% of affected users), 58 reports.

iOS OOM kills on devices with 3GB RAM or less (XR, SE, iPad 9) after memory warnings, mostly at Citadel_02 scene load. Reduce memory footprint of that scene.

Rule: `{"exception_contains": "OOM_KILL"}`

## 5. store_purchase_complete

24 users (8% of affected users), 37 reports.

Crash in StoreScreen::OnPurchaseComplete on the main thread after an IAP purchase starts. Likely the screen is destroyed or the callback is null when the purchase completes.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. navmesh_stack_overflow

22 users (7% of affected users), 31 reports.

Recursive NavMesh::ExpandNode overflows the stack on the AI thread around the harbour_02 checkpoints. Make the expansion iterative or cap the depth.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 7. vk_out_of_date_unhandled

19 users (6% of affected users), 27 reports.

Android Vulkan swapchain returns OUT_OF_DATE on orientation change or split-screen resize and the code asserts. Handle it by recreating the swapchain.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 8. gamepad_poll_disconnect

16 users (5% of affected users), 24 reports.

The input thread polls a gamepad after it has disconnected. Add a validity check or lock around device removal.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. texturecache_acquire

13 users (4% of affected users), 22 reports.

Streaming thread crashes in TextureCache Acquire/Release after memory warnings and texture quality reduction. Textures are freed while the mip streamer still uses them.

Rule: `{"thread": ["streaming"]}`

## 10. save_chunk_INV2

10 users (3% of affected users), 45 reports.

The save serializer asserts on an unknown 'INV2' chunk after a cloud save download at the main menu. Only about 10 users, who repeat the crash. Likely a newer save format read by an older build, or a corrupted save.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 3 turns, 18 tool calls, 19.4s, $0.058. Stopped: finished.
