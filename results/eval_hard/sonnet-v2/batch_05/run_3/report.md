# Crash triage report

499 reports from 290 users, 7 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_after_foreground | 112 | 168 |
| 2 | texture_quality_reduce_race | 42 | 62 |
| 3 | texture_chunk_activate | 25 | 48 |
| 4 | store_purchase_callback | 23 | 33 |
| 5 | vk_pipeline_compile_adreno | 22 | 39 |
| 6 | navmesh_stack_overflow | 19 | 29 |
| 7 | save_assert_cloud_load | 17 | 90 |

## 1. audio_voice_after_foreground

112 users (39% of affected users), 168 reports.

Audio thread crash in AudioMixer::MixVoices/VoiceBuffer::Read right after app_background→app_foreground (both iOS and Android). Likely voice buffers freed or invalidated on backgrounding/audio focus loss while the mixer callback keeps running. Check audio teardown/resume synchronization.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. texture_quality_reduce_race

42 users (14% of affected users), 62 reports.

Streaming-thread crashes in TextureCache::Acquire/Release (MipStreamer::UploadNextMip) after memory_warning and texture_quality_reduced. Textures are likely freed during the quality downgrade while mip uploads are in flight. Check locking between the downgrade and the streaming thread.

Rule: `{"top_frame_contains": "TextureCache"}`

## 3. texture_chunk_activate

25 users (9% of affected users), 48 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6–c8, only on 2.4.0. Likely a missing or invalid texture for those chunks. Check that content and whether 2.4.1 fixed it.

Rule: `{"top_frame_contains": "TextureCache", "frame_contains": "LevelStreamer::ActivateChunk"}`

## 4. store_purchase_callback

23 users (8% of affected users), 33 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete, called from PurchaseManager::DispatchResult after iap_purchase_started. Likely the callback uses a StoreScreen that has been destroyed or changed scene. Add a lifetime or null check on the callback.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. vk_pipeline_compile_adreno

22 users (8% of affected users), 39 reports.

Crash inside vulkan.adreno.so vkCreateGraphicsPipelines from VkPipelineCache::Compile, Android Adreno GPUs with driver V@0502.0 only. Often seen at launch. Suspect a driver bug or a bad pipeline cache blob; consider invalidating the cache or working around that driver version.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 6. navmesh_stack_overflow

19 users (7% of affected users), 29 reports.

Stack overflow from unbounded recursion in NavMesh::ExpandNode on Harbour_02 after checkpoints cp3–cp5. Affects both platforms. Make the search iterative or add a depth limit, and check the Harbour_02 navmesh data.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 7. save_assert_cloud_load

17 users (6% of affected users), 90 reports.

Main-thread assert (SaveSerializer::ReadChunk) at launch after cloud_save_downloaded, from only ~17 users repeating it, mostly on 2.4.1. Probably corrupt or incompatible cloud save data that is retried each launch. Validate the save and fail gracefully instead of asserting.

Rule: `{"top_frame_contains": "Assert::Fail"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 15 tool calls, 19.5s, $0.080. Stopped: finished.
