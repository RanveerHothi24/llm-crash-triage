# Crash triage report

499 reports from 290 users, 8 groups, 0 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_after_foreground | 112 | 168 |
| 2 | texture_quality_reduce_race | 42 | 62 |
| 3 | main_thread_misc_corruption | 30 | 30 |
| 4 | texture_chunk_activate | 25 | 48 |
| 5 | iap_purchase_callback | 23 | 33 |
| 6 | vk_pipeline_compile_adreno | 22 | 39 |
| 7 | navmesh_recursion_overflow | 19 | 29 |
| 8 | cloud_save_assert | 17 | 90 |

## 1. audio_voice_after_foreground

112 users (39% of affected users), 168 reports.

Audio render thread crashes in VoiceBuffer::Read or AudioMixer::MixVoices (oboe or AURemoteIO callback) right after app_background then app_foreground. Voice buffers are likely invalidated while backgrounded and audio resumes with stale voices. Affects all platforms and versions, so check audio-session resume and voice lifetime.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. texture_quality_reduce_race

42 users (14% of affected users), 62 reports.

Streaming-thread crash in TextureCache Acquire/Release via MipStreamer::UploadNextMip right after a memory warning and texture_quality_reduced. Race between quality reduction freeing textures and mip uploads. Affects all devices and versions, so check locking and lifetime in the quality-reduction path.

Rule: `{"top_frame_contains": "TextureCache::", "frame_contains": "MipStreamer"}`

## 3. main_thread_misc_corruption

30 users (10% of affected users), 30 reports.

Low-volume main-thread crashes under Engine::RunFrame in many unrelated functions (JsonReader, Localization, ReplayRecorder, PhotoMode, Achievement, Telemetry and others). They share no breadcrumb or device pattern, so this is probably memory corruption or a use-after-free elsewhere. Try ASan or hardened malloc to find it.

Rule: `{"frame_contains": "Engine::RunFrame"}`

## 4. texture_chunk_activate

25 users (9% of affected users), 48 reports.

Main-thread crash in TextureCache::Acquire from MaterialInstance::Bind during LevelStreamer::ActivateChunk on Canyon_03 chunks c6-c8, only in 2.4.0. Likely a texture missing or freed for those chunks; check the 2.4.1 fix and the Canyon_03 asset or streaming changes.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "LevelStreamer::ActivateChunk"}`

## 5. iap_purchase_callback

23 users (8% of affected users), 33 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete when PurchaseManager dispatches the result from BillingBridge or the main queue after iap_purchase_started. The store screen is likely gone, or a stale pointer is used, by the time the callback arrives. Check callback lifetime and null-guarding.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. vk_pipeline_compile_adreno

22 users (8% of affected users), 39 reports.

Crash inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile. It is Android only and occurs only on the Adreno driver build V@0502.0. Check the pipeline cache data, shader compile, and a driver-specific workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 7. navmesh_recursion_overflow

19 users (7% of affected users), 29 reports.

Stack overflow (guard page hit) from unbounded recursion in NavMesh::ExpandNode on Harbour_02 after checkpoints cp3-cp5. Affects iOS and Android. Convert to an iterative search or add a depth limit, and check the Harbour_02 navmesh data for cycles.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 8. cloud_save_assert

17 users (6% of affected users), 90 reports.

Main-thread assertion abort (SaveSerializer::ReadChunk) at launch after cloud_save_downloaded, then menu_open main. It comes from only 17 users who crash repeatedly, so it is likely a corrupt or incompatible cloud save. It is mostly in 2.4.1. Check save format validation and handle bad saves gracefully instead of asserting.

Rule: `{"top_frame_contains": "Assert::Fail"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 16 tool calls, 21.8s, $0.094. Stopped: finished.
