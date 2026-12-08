# Crash triage report

500 reports from 296 users, 11 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voicebuffer_read_after_foreground | 86 | 105 |
| 2 | mixvoices | 45 | 52 |
| 3 | adreno_pipeline_compile | 40 | 84 |
| 4 | oom_kill | 30 | 58 |
| 5 | store_purchase_complete | 24 | 37 |
| 6 | navmesh_stack_overflow | 22 | 31 |
| 7 | vk_out_of_date_unhandled | 19 | 27 |
| 8 | gamepad_poll_disconnect | 16 | 24 |
| 9 | texturecache_acquire | 11 | 16 |
| 10 | save_chunk_INV2 | 10 | 45 |
| 11 | texturecache_release | 4 | 6 |

## 1. voicebuffer_read_after_foreground

86 users (29% of affected users), 105 reports.

Audio thread reads an invalid VoiceBuffer after the app returns from background. Affects both platforms and all versions. Check VoiceBuffer lifetime across audio session suspend/resume.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. mixvoices

45 users (15% of affected users), 52 reports.

AudioMixer::MixVoices crashes on the audio thread right after foreground, with audio route changes and interruptions beforehand. It may share a root cause with the VoiceBuffer group. Check handling of audio interruptions and route changes.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 3. adreno_pipeline_compile

40 users (14% of affected users), 84 reports.

Android-only crash inside vkCreateGraphicsPipelines in the Adreno driver (build 0502.0), often at app launch. Check the pipeline cache data and shader compile, and consider a driver-specific workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. oom_kill

30 users (10% of affected users), 58 reports.

iOS OOM kills on low-RAM devices (3GB or less) after memory warnings and Citadel_02 loads. Reduce the Citadel_02 memory footprint.

Rule: `{"exception_contains": "OOM_KILL"}`

## 5. store_purchase_complete

24 users (8% of affected users), 37 reports.

Invalid dereference in StoreScreen::OnPurchaseComplete after an IAP purchase starts. Check for the store UI being destroyed before the callback fires.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. navmesh_stack_overflow

22 users (7% of affected users), 31 reports.

AI thread stack overflow in recursive NavMesh::ExpandNode, always at harbour_02 checkpoints 3 to 5. Make the expansion iterative or bound its depth.

Rule: `{"message_contains": "Stack guard"}`

## 7. vk_out_of_date_unhandled

19 users (6% of affected users), 27 reports.

Android render thread asserts on VK_ERROR_OUT_OF_DATE_KHR after an orientation change or split-screen resize. Swapchain recreation is missing.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 8. gamepad_poll_disconnect

16 users (5% of affected users), 24 reports.

GamepadDevice::Poll on the input thread crashes after a controller disconnects. Check device handle lifetime and guard against polling a removed device.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. texturecache_acquire

11 users (4% of affected users), 16 reports.

Streaming thread crash in TextureCache::Acquire right after texture quality is reduced under a memory warning. Likely a race with eviction or reallocation.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

## 10. save_chunk_INV2

10 users (3% of affected users), 45 reports.

Launch crash from an assertion on an unrecognised 'INV2' save chunk after a cloud save download. Affects about 10 users, who crash repeatedly, on 2.4.x. Add INV2 support or skip unknown chunks.

Rule: `{"message_contains": "INV2"}`

## 11. texturecache_release

4 users (1% of affected users), 6 reports.

TextureCache::Release crashes on the streaming thread after a texture quality reduction. It is the same race as the Acquire group, so fix them together.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

---

Model claude-sonnet-5-5, prompt v1, effort medium. 6 turns, 19 tool calls, 29.4s, $0.090. Stopped: finished.
