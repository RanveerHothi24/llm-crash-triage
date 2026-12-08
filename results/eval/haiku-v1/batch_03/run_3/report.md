# Crash triage report

500 reports from 326 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_buffer_read | 105 | 151 |
| 2 | navmesh_expand_stack_overflow | 54 | 81 |
| 3 | texture_streaming_memory | 48 | 79 |
| 4 | vulkan_swapchain_out_of_date | 32 | 43 |
| 5 | gamepad_poll_on_disconnect | 24 | 35 |
| 6 | store_purchase_complete_crash | 21 | 30 |
| 7 | adreno_pipeline_compile_crash | 13 | 21 |
| 8 | low_memory_oom_kill | 8 | 19 |
| 9 | save_chunk_inv2_unrecognised | 6 | 26 |

## 1. audio_voice_buffer_read

105 users (32% of affected users), 151 reports.

Audio-thread SIGSEGV/bad-access crashes in VoiceBuffer::Read and AudioMixer::MixVoices (151 reports, about 105 users, both Android and iOS, all app versions). Every report has app_background then app_foreground just before the crash, and many have audio_focus_lost, so the likely cause is voice buffers being freed or reused while the mixer callback still reads them after a background/foreground or audio-focus transition. Check the voice/buffer lifecycle on resume and audio focus changes first.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_expand_stack_overflow

54 users (17% of affected users), 81 reports.

AI-thread stack guard page hits in NavMesh::ExpandNode (81 reports, about 54 users), concentrated on Harbour_02 checkpoints 3 to 5 across Android and iOS. The likely cause is unbounded or very deep recursion in NavMesh node expansion on this level's navmesh. Check the recursion depth or add an iterative/bounded expansion, and test Harbour_02 checkpoints 4 and 5.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_streaming_memory

48 users (15% of affected users), 79 reports.

Streaming-thread and main-thread SIGSEGV/bad-access in TextureCache::Acquire and Release (79 reports, about 48 users, both platforms). These reports often follow memory_warning and texture_quality_reduced events, and many occur on Canyon_03 chunk activations, so the likely cause is texture memory being freed or evicted while mip upload or chunk activation still references it. Check the eviction and downgrade path against the streaming thread, starting with Canyon_03.

Rule: `{"top_frame_contains": "TextureCache", "none_of": [{"exception_contains": "OOM"}]}`

## 4. vulkan_swapchain_out_of_date

32 users (10% of affected users), 43 reports.

Android SIGABRT from an assertion that VK_ERROR_OUT_OF_DATE_KHR is not handled in Assert::Fail under VkRenderer::Present (43 reports, about 32 users, Android only). It follows orientation changes or split-screen window resizes, so the likely cause is that the swapchain-out-of-date result is asserted instead of triggering a swapchain recreate. Check the Present and RecreateSwapchain paths for rotation and resize, starting with Mali-G52 and Galaxy A14 devices.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. gamepad_poll_on_disconnect

24 users (7% of affected users), 35 reports.

Input-thread SIGSEGV/bad-access in GamepadDevice::Poll (35 reports, about 24 users), always right after controller_disconnected. The likely cause is the device list or handle being used after a controller is removed, with no null check. Check the disconnect path in GamepadDevice and InputRouter, and test pairing and unpairing a controller during menus and gameplay.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. store_purchase_complete_crash

21 users (6% of affected users), 30 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult and the Android BillingBridge onResult (30 reports, about 21 users, mostly Android). The likely cause is the billing callback running after the store screen or scene has been torn down, so a stale or null pointer is dereferenced. Check whether the store screen is still valid when the purchase result returns, and whether the callback is posted to the main thread.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. adreno_pipeline_compile_crash

13 users (4% of affected users), 21 reports.

Android render-thread SIGSEGV inside the Adreno driver's vkCreateGraphicsPipelines, called from VkPipelineCache::Compile (21 reports, about 13 users). All reports share Adreno driver build V@0502.0 on Galaxy S22, A52, Moto G Power, Redmi Note 10 and similar devices, mostly right after app_launch or in garage menus. The likely cause is a driver bug in pipeline creation on that build. Check for a pipeline cache warm-up on launch, and consider a workaround or a driver-version guard.

Rule: `{"top_frame_contains": "VkPipelineCache"}`

## 8. low_memory_oom_kill

8 users (2% of affected users), 19 reports.

iOS OS kills under memory pressure (17 reports, about 8 users), all on 3 GB devices (iPhone XR, iPhone SE 2nd gen, iPad 9th gen) with A12 or A13 GPUs. They nearly always follow memory_warning and a Citadel_02 scene load. The likely cause is peak memory on Citadel_02 exceeding the budget for 3 GB devices. Check the Citadel_02 asset budget and particle, audio bank and texture allocations on load, and consider lowering quality tiers for devices at or under 3 GB.

Rule: `{"message_contains": "memory pressure"}`

## 9. save_chunk_inv2_unrecognised

6 users (2% of affected users), 26 reports.

Main-thread SIGABRT at launch or menu open after cloud_save_downloaded, with the assertion that save chunk 'INV2' is not recognised (26 reports, about 6 users, mixed platforms and versions). The likely cause is a save file written by a newer or different build, or a corrupted cloud save, that the serializer rejects with an assert. Check the save format versioning and whether the cloud save is being downloaded from another build.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 6 turns, 27 tool calls, 28.5s, $0.008. Stopped: finished.
