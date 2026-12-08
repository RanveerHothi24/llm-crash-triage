# Crash triage report

499 reports from 290 users, 7 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_mixer_bg_resume | 112 | 168 |
| 2 | texture_acquire_mip_streaming | 42 | 62 |
| 3 | texture_acquire_chunk_activate | 25 | 48 |
| 4 | iap_purchase_complete | 23 | 33 |
| 5 | adreno_vulkan_pipeline_compile | 22 | 39 |
| 6 | navmesh_recursion_overflow | 19 | 29 |
| 7 | save_load_assert | 17 | 90 |

## 1. audio_mixer_bg_resume

112 users (39% of affected users), 168 reports.

Audio thread crash in VoiceBuffer::Read/AudioMixer::MixVoices right after app_background→app_foreground, often with audio_focus_lost. Likely voice buffers freed or reset on backgrounding while the audio callback keeps mixing. Affects both platforms and all versions; check the audio lifecycle and locking on pause/resume.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. texture_acquire_mip_streaming

42 users (14% of affected users), 62 reports.

Streaming-thread crash in TextureCache Acquire/Release from MipStreamer::UploadNextMip, right after a memory_warning and texture_quality_reduced. Likely a race: textures are freed when quality drops while mip uploads are still in flight. Affects all devices under memory pressure.

Rule: `{"frame_contains": "MipStreamer"}`

## 3. texture_acquire_chunk_activate

25 users (9% of affected users), 48 reports.

Main-thread crash in TextureCache::Acquire from MaterialInstance::Bind during LevelStreamer::ActivateChunk, on Canyon_03 chunks c6–c8. Only in 2.4.0, so it looks like a bad asset or texture handle for those chunks. Check the Canyon_03 chunk texture references.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "LevelStreamer::ActivateChunk"}`

## 4. iap_purchase_complete

23 users (8% of affected users), 33 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete, reached through PurchaseManager::DispatchResult from the billing callback. It always follows iap_purchase_started. Likely the store screen is destroyed or null when the purchase result arrives. Check the callback lifetime.

Rule: `{"top_frame_contains": "StoreScreen"}`

## 5. adreno_vulkan_pipeline_compile

22 users (8% of affected users), 39 reports.

Android-only SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) from VkPipelineCache::Compile. It only happens on Adreno driver V@0502.0. Check the pipeline cache data or shader being compiled, and consider a driver workaround or blocklist.

Rule: `{"top_frame_contains": "VkPipelineCache"}`

## 6. navmesh_recursion_overflow

19 users (7% of affected users), 29 reports.

Stack overflow (guard page hit) from recursive NavMesh::ExpandNode on Harbour_02 after checkpoints cp3–cp5. Unbounded recursion in pathfinding. Make the search iterative or add a depth limit.

Rule: `{"top_frame_contains": "NavMesh"}`

## 7. save_load_assert

17 users (6% of affected users), 90 reports.

Assertion abort on the main thread at launch, after cloud_save_downloaded and menu_open main (SaveSerializer::ReadChunk). Only 17 users produce 90 reports, so they crash repeatedly, probably on a corrupt or incompatible cloud save. Only 2.4.0 and 2.4.1 are affected. Check save validation and version migration.

Rule: `{"top_frame_contains": "Assert::Fail"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 19 tool calls, 26.9s, $0.108. Stopped: finished.
