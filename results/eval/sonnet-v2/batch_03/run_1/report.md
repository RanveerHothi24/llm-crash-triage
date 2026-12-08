# Crash triage report

500 reports from 326 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_bg_fg_voice_race | 105 | 151 |
| 2 | navmesh_stack_overflow | 54 | 81 |
| 3 | texture_cache_quality_reduce | 50 | 81 |
| 4 | vk_swapchain_out_of_date | 32 | 43 |
| 5 | gamepad_disconnect_poll | 24 | 35 |
| 6 | iap_purchase_callback | 21 | 30 |
| 7 | adreno_pipeline_compile | 13 | 21 |
| 8 | oom_low_ram_ios | 8 | 17 |
| 9 | save_chunk_inv2 | 6 | 26 |

## 1. audio_bg_fg_voice_race

105 users (32% of affected users), 151 reports.

Audio thread crashes in VoiceBuffer::Read or AudioMixer::MixVoices right after app_background then app_foreground. Voice buffers are likely released or invalidated on backgrounding while the audio callback still mixes them. It affects both platforms and all versions, and is the largest group. Check the audio lifecycle and focus handling on resume.

Rule: `{"thread": ["audio"]}`

## 2. navmesh_stack_overflow

54 users (17% of affected users), 81 reports.

The AI thread hits the stack guard page in NavMesh::ExpandNode after checkpoints in harbour_02 (cp3-cp5). This is likely unbounded recursion in pathfinding. Convert it to an iterative search or add a depth limit, and test on the harbour_02 navmesh.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_cache_quality_reduce

50 users (15% of affected users), 81 reports.

TextureCache::Acquire/Release crashes on the streaming thread and on main during chunk activation (Canyon_03). They follow memory_warning and texture_quality_reduced events. Textures are likely evicted during a quality downgrade while MipStreamer or MaterialInstance still holds them. Mostly 2.4.0, so check the quality-reduction path for a missing lock or refcount.

Rule: `{"top_frame_contains": "TextureCache"}`

## 4. vk_swapchain_out_of_date

32 users (10% of affected users), 43 reports.

Android-only Mali devices abort on render thread because VK_ERROR_OUT_OF_DATE_KHR is asserted instead of handled. It follows orientation changes and split-screen resizes. Recreate the swapchain on OUT_OF_DATE in Present and RecreateSwapchain.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. gamepad_disconnect_poll

24 users (7% of affected users), 35 reports.

The input thread dereferences a bad pointer in GamepadDevice::Poll right after controller_disconnected. The device object is probably freed on disconnect while the poll loop still uses it. Check device lifetime and locking in InputRouter.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. iap_purchase_callback

21 users (6% of affected users), 30 reports.

The main thread crashes in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult, on both the billing bridge and StoreKit paths. It follows iap_purchase_started and likely means the callback arrives after the store screen or scene has been torn down. Check callback lifetime and add null or weak-reference guards.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. adreno_pipeline_compile

13 users (4% of affected users), 21 reports.

Adreno-only render-thread SEGV inside vkCreateGraphicsPipelines, called from VkPipelineCache::Compile. All reports are on driver V@0502.0, and many happen at launch. Likely a driver bug or a bad pipeline cache. Check for a stale cache blob and consider a workaround or a cache reset for that driver.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. oom_low_ram_ios

8 users (2% of affected users), 17 reports.

The OS kills the app under memory pressure on iPhone XR, SE2 and iPad 9, all with 3GB RAM or less. It happens mostly around the Citadel_02 scene load and after memory warnings. Reduce the memory footprint of that scene and of the level-streaming budget on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 9. save_chunk_inv2

6 users (2% of affected users), 26 reports.

The save serializer asserts on an unknown 'INV2' chunk right after launch, following a cloud_save_downloaded event. Only 6 users are affected, but they crash repeatedly on every launch. Probably a save written by a newer or different build. Make the serializer skip unknown chunks and check what writes INV2.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 17 tool calls, 25.9s, $0.102. Stopped: finished.
