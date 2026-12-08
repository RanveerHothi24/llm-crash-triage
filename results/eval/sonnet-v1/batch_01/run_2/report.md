# Crash triage report

500 reports from 296 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voicebuffer_read_after_foreground | 86 | 105 |
| 2 | mixvoices | 45 | 52 |
| 3 | oom_texture_cache | 43 | 80 |
| 4 | pipeline_cache_compile | 40 | 84 |
| 5 | store_purchase_complete | 24 | 37 |
| 6 | navmesh_stack_overflow | 22 | 31 |
| 7 | vk_out_of_date_unhandled | 19 | 27 |
| 8 | gamepad_poll | 16 | 24 |
| 9 | save_chunk_INV2 | 10 | 45 |

## 1. voicebuffer_read_after_foreground

86 users (29% of affected users), 105 reports.

Audio thread segfault in VoiceBuffer::Read right after app_foreground, on both platforms. Likely buffers are freed or invalid during background and still read on resume. Check the audio focus and interruption resume path.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. mixvoices

45 users (15% of affected users), 52 reports.

AudioMixer::MixVoices crashes on the audio thread after app_foreground, mostly iOS. Probably the same background/resume voice lifecycle problem as VoiceBuffer::Read, with audio route or interruption events. Fix together with it.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 3. oom_texture_cache

43 users (15% of affected users), 80 reports.

Memory pressure on low-RAM iOS devices (iPhone XR, SE, iPad 9th gen) around the Citadel_02 scene load. It includes OOM kills and crashes in TextureCache, physics, audio bank and streaming after memory warnings. Reduce Citadel_02 memory footprint and check texture release during quality reduction.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache"}, {"exception_contains": "OOM_KILL"}, {"breadcrumb_contains": "memory_warning"}]}`

## 4. pipeline_cache_compile

40 users (14% of affected users), 84 reports.

Android-only render thread segfault in VkPipelineCache::Compile on Adreno GPUs, often right after app_launch. Check the pipeline cache load/validation, in particular a stale or corrupt cache blob and driver versions.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 5. store_purchase_complete

24 users (8% of affected users), 37 reports.

Main thread null/invalid dereference in StoreScreen::OnPurchaseComplete after iap_purchase_started, on both platforms and all versions. Likely the callback fires after the store UI is destroyed. Check the lifetime of the object the callback uses.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. navmesh_stack_overflow

22 users (7% of affected users), 31 reports.

AI thread stack overflow in NavMesh::ExpandNode, always on the harbour_02 checkpoints. Recursive expansion is probably unbounded. Make it iterative or add a depth limit.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 7. vk_out_of_date_unhandled

19 users (6% of affected users), 27 reports.

Android render thread asserts because VK_ERROR_OUT_OF_DATE_KHR is not handled after orientation change or split-screen resize. Recreate the swapchain when this result is returned.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 8. gamepad_poll

16 users (5% of affected users), 24 reports.

Input thread crash in GamepadDevice::Poll after controller_disconnected. The device object is probably used after it is removed. Guard the poll against disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. save_chunk_INV2

10 users (3% of affected users), 45 reports.

Main thread asserts at launch or main menu after a cloud save download contains an unknown 'INV2' chunk. It hits only about 10 users repeatedly, on 2.4.x. Likely a newer save format that the serializer can't read. Make the serializer skip unknown chunks.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 4 turns, 16 tool calls, 26.2s, $0.072. Stopped: finished.
