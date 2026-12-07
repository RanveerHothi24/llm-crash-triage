# Crash triage report

500 reports from 326 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_resume_race | 105 | 151 |
| 2 | navmesh_recursion_harbour02 | 54 | 81 |
| 3 | texturecache_after_quality_drop | 36 | 56 |
| 4 | vk_swapchain_out_of_date | 32 | 43 |
| 5 | gamepad_disconnect_poll | 24 | 35 |
| 6 | purchase_callback_crash | 21 | 30 |
| 7 | adreno_pipeline_compile | 13 | 21 |
| 8 | texturecache_chunk_activate | 12 | 23 |
| 9 | oom_kill | 8 | 19 |
| 10 | save_chunk_inv2 | 6 | 26 |

## 1. audio_resume_race

105 users (32% of affected users), 151 reports.

Audio thread crashes in VoiceBuffer::Read or AudioMixer::MixVoices, always right after app_background then app_foreground. It affects both platforms and all versions. Likely the voice buffers are torn down or reset on background while the audio callback is still running. Check the lifecycle and audio-callback synchronisation.

Rule: `{"thread": ["audio"]}`

## 2. navmesh_recursion_harbour02

54 users (17% of affected users), 81 reports.

AI-thread stack overflow (guard page hit) from recursive NavMesh::ExpandNode in Harbour_02 after checkpoints cp3 to cp5. It hits both platforms. The recursion is unbounded or the navmesh has a cycle at those checkpoints. Make the search iterative or add a visited set and depth limit.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texturecache_after_quality_drop

36 users (11% of affected users), 56 reports.

Streaming-thread crashes in TextureCache::Acquire or Release right after a memory_warning and a texture_quality_reduced event. This looks like a race or use-after-free when the cache is shrunk while MipStreamer is uploading. It affects all platforms. Check the locking around the quality-downgrade path.

Rule: `{"top_frame_contains": "TextureCache", "thread": ["streaming"]}`

## 4. vk_swapchain_out_of_date

32 users (10% of affected users), 43 reports.

Android render thread aborts on an unhandled VK_ERROR_OUT_OF_DATE_KHR in Present or RecreateSwapchain. It follows an orientation change or split-screen resize and only happens on Mali GPUs. Handle OUT_OF_DATE and SUBOPTIMAL by recreating the swapchain.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. gamepad_disconnect_poll

24 users (7% of affected users), 35 reports.

Input-thread crash in GamepadDevice::Poll right after controller_disconnected. The device object is probably freed while the input thread still polls it. Add a lifetime guard or lock around disconnect handling.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. purchase_callback_crash

21 users (6% of affected users), 30 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete, reached from the billing bridge (Android) or the main dispatch queue (iOS), after iap_purchase_started. The store screen or its state is probably gone when the async result arrives. Check null and lifetime handling of the callback target.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. adreno_pipeline_compile

13 users (4% of affected users), 21 reports.

Render-thread SIGSEGV inside vulkan.adreno.so (vkCreateGraphicsPipelines) from VkPipelineCache::Compile. It is only on Adreno GPUs with driver V@0502.0, often at app launch. This is a driver bug or bad pipeline cache data. Consider a driver-version workaround or invalidating the pipeline cache.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. texturecache_chunk_activate

12 users (4% of affected users), 23 reports.

Main-thread TextureCache::Acquire crash via MaterialInstance::Bind during LevelStreamer::ActivateChunk of Canyon_03 chunks c6 to c8. It is only on version 2.4.0, so it is probably fixed in 2.4.1 or tied to 2.4.0 content. Check the textures or materials in those chunks.

Rule: `{"top_frame_contains": "TextureCache"}`

## 9. oom_kill

8 users (2% of affected users), 19 reports.

iOS low-RAM devices (3GB or less: iPhone XR and SE) are killed by the OS under memory pressure. Many of the kills follow the Citadel_02 scene load and memory warnings. The stacks are random. Reduce memory use in Citadel_02 and on low-end devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 10. save_chunk_inv2

6 users (2% of affected users), 26 reports.

The main thread asserts on an unknown 'INV2' chunk in save_serializer right after launch, following a cloud save download. It hits only a few users (6), who crash repeatedly. A newer or other-version save format is probably being loaded. Make the serializer skip unknown chunks instead of asserting, and check the cloud save version.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 18 tool calls, 24.8s, $0.107. Stopped: finished.
