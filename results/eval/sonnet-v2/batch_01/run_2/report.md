# Crash triage report

500 reports from 296 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voicebuffer_read_after_foreground | 107 | 157 |
| 2 | adreno_pipeline_compile | 40 | 84 |
| 3 | oom_kill | 30 | 58 |
| 4 | iap_purchase_callback | 24 | 37 |
| 5 | navmesh_recursion_overflow | 22 | 31 |
| 6 | vk_out_of_date_swapchain | 19 | 27 |
| 7 | gamepad_disconnect_poll | 16 | 24 |
| 8 | texture_cache_after_quality_reduce | 13 | 22 |
| 9 | save_chunk_INV2 | 10 | 45 |

## 1. voicebuffer_read_after_foreground

107 users (36% of affected users), 157 reports.

Audio-thread segfaults in VoiceBuffer::Read or AudioMixer::MixVoices, always right after app_background then app_foreground. Voice buffers are likely released or invalidated on backgrounding while the audio callback keeps mixing. It hits iOS and Android on all versions. Check the audio session or stream restart path and the locking of voice buffer teardown.

Rule: `{"thread": ["audio"]}`

## 2. adreno_pipeline_compile

40 users (14% of affected users), 84 reports.

Render-thread SIGSEGV inside vulkan.adreno.so called from vkCreateGraphicsPipelines via VkPipelineCache::Compile. It is Android with Adreno GPUs only, often at launch. Suspect an Adreno driver bug or a bad pipeline cache blob. Check cache validation and versioning, and consider a driver-specific workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. oom_kill

30 users (10% of affected users), 58 reports.

iOS OS kills under memory pressure on low-RAM devices (3GB or less: iPhone XR, SE 2, iPad 9). They follow a memory_warning and a Citadel_02 scene load. The stack is arbitrary. Reduce memory use in Citadel_02 and respond to memory warnings.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. iap_purchase_callback

24 users (8% of affected users), 37 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete, reached from PurchaseManager::DispatchResult. Breadcrumbs show iap_purchase_started before it. The callback probably uses a store screen or object that is already gone. It hits iOS and Android. Check the lifetime of the UI object and the callback.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. navmesh_recursion_overflow

22 users (7% of affected users), 31 reports.

Stack overflow (guard page hit) on the ai thread, from NavMesh::ExpandNode recursing without bound. It happens in Harbour_02 after checkpoints cp3 to cp5. Replace the recursion with an iterative search or add a depth limit, and check the Harbour_02 navmesh data.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 6. vk_out_of_date_swapchain

19 users (6% of affected users), 27 reports.

Render-thread abort because VK_ERROR_OUT_OF_DATE_KHR is not handled in Present or RecreateSwapchain. Android with Mali GPUs. It follows orientation changes or split-screen resizes. Handle out-of-date and suboptimal results by recreating the swapchain.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 7. gamepad_disconnect_poll

16 users (5% of affected users), 24 reports.

Input-thread crash in GamepadDevice::Poll right after controller_disconnected. The device object is probably freed while the input thread is still polling it. Add proper synchronisation or lifetime handling on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. texture_cache_after_quality_reduce

13 users (4% of affected users), 22 reports.

Streaming-thread crash in TextureCache::Acquire or Release after a memory_warning and a texture_quality_reduced event. A race between texture eviction on quality reduction and the mip streamer. Check locking in the cache during quality changes.

Rule: `{"top_frame_contains": "TextureCache::"}`

## 9. save_chunk_INV2

10 users (3% of affected users), 45 reports.

Main-thread assertion on menu_open after a cloud_save_downloaded: save chunk 'INV2' is not recognised. Only 10 users are affected, each crashing repeatedly. Versions 2.4.0 and 2.4.1 only. Likely a newer or incompatible save format, so make the serializer skip unknown chunks and check the cloud save versions.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 17 tool calls, 21.7s, $0.092. Stopped: finished.
