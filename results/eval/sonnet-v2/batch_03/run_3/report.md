# Crash triage report

500 reports from 326 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_after_background | 105 | 151 |
| 2 | navmesh_stack_overflow | 54 | 81 |
| 3 | texture_cache_use_after_free | 50 | 81 |
| 4 | vk_out_of_date_unhandled | 32 | 43 |
| 5 | gamepad_poll_disconnect | 24 | 35 |
| 6 | purchase_complete_dangling_ui | 21 | 30 |
| 7 | adreno_pipeline_compile_driver | 13 | 21 |
| 8 | oom_kills | 8 | 17 |
| 9 | save_chunk_INV2_unknown | 6 | 26 |

## 1. audio_voice_after_background

105 users (32% of affected users), 151 reports.

The audio thread crashes in VoiceBuffer::Read or AudioMixer::MixVoices right after app_background and app_foreground. The likely cause is that voice buffers are freed or reset on backgrounding while the mixer callback keeps running. It affects all platforms and versions. Check the audio session or stream restart path and its locking.

Rule: `{"thread": ["audio"]}`

## 2. navmesh_stack_overflow

54 users (17% of affected users), 81 reports.

NavMesh::ExpandNode recurses until it hits the stack guard page on the AI thread. It follows the checkpoint_reached breadcrumbs for harbour_02 (cp3 to cp5), and it is worst on 2.4.1. Make the expansion iterative or bound the depth, and check the Harbour_02 navmesh data.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_cache_use_after_free

50 users (15% of affected users), 81 reports.

TextureCache::Acquire and Release crash on the streaming and main threads after memory_warning and texture_quality_reduced. The likely cause is that textures are evicted when quality drops while MipStreamer or MaterialInstance still holds them. It is worst on 2.4.0 and in the Canyon_03 chunks. Check the synchronisation between the eviction and streaming paths.

Rule: `{"top_frame_contains": "TextureCache"}`

## 4. vk_out_of_date_unhandled

32 users (10% of affected users), 43 reports.

On Android Mali devices, VK_ERROR_OUT_OF_DATE_KHR hits an assert in Present or RecreateSwapchain after an orientation change or a split-screen resize. Treat it as a recoverable error and recreate the swapchain instead of asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. gamepad_poll_disconnect

24 users (7% of affected users), 35 reports.

GamepadDevice::Poll crashes on the input thread right after controller_disconnected. The poll thread is probably using a device object that was freed on disconnect. Check the lifetime of the device and the locking in InputRouter.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. purchase_complete_dangling_ui

21 users (6% of affected users), 30 reports.

StoreScreen::OnPurchaseComplete crashes on the main thread via PurchaseManager::DispatchResult after an iap_purchase_started breadcrumb. The billing callback likely reaches a destroyed or null StoreScreen. Check the callback lifetime and add a null or weak-reference guard.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. adreno_pipeline_compile_driver

13 users (4% of affected users), 21 reports.

On Adreno GPUs with driver V@0502.0, vkCreateGraphicsPipelines crashes inside VkPipelineCache::Compile, often at launch. This looks like a driver bug or a bad pipeline cache blob. Check whether the cache is validated or invalidated per driver version, and consider a workaround for that driver.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. oom_kills

8 users (2% of affected users), 17 reports.

The OS killed the process under memory pressure on iPhones with 3 GB of RAM or less (XR and SE 2). It follows memory_warning and Citadel_02 scene loads. Reduce the memory footprint of Citadel_02 and respond to memory warnings earlier.

Rule: `{"exception_contains": "OOM_KILL"}`

## 9. save_chunk_INV2_unknown

6 users (2% of affected users), 26 reports.

The save serializer asserts on an unknown 'INV2' chunk right after a cloud save download at launch. The cause is probably a save written in a newer format. Only 6 users are affected, but they crash on every launch. Make the serializer skip unknown chunks or add INV2 support.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 17 tool calls, 22.9s, $0.091. Stopped: finished.
