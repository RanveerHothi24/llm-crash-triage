# Crash triage report

499 reports from 290 users, 9 groups, 18 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_buffer | 112 | 168 |
| 2 | mip_streaming_texture_crash | 42 | 62 |
| 3 | canyon_chunk_texture_crash | 25 | 48 |
| 4 | iap_purchase_callback | 23 | 33 |
| 5 | vulkan_pipeline_compile | 22 | 39 |
| 6 | navmesh_stack_overflow | 19 | 29 |
| 7 | cloud_save_assert | 17 | 90 |
| 8 | json_reader_parse | 7 | 7 |
| 9 | localization_lookup | 5 | 5 |

## 1. audio_voice_buffer

112 users (39% of affected users), 168 reports.

VoiceBuffer::Read and AudioMixer::MixVoices (via oboe/AAudio and AudioToolbox) crash on background threads with invalid memory access, almost always right after app_foreground, sometimes after audio_focus_lost. Affects 168 reports across iOS and Android, spread over all versions (2.3.2 to 2.4.1) and mostly high-RAM devices, so it is not a low-memory issue. Check whether voice buffers are freed or not re-created when the app returns from background or audio focus is regained, and whether the audio stream callback outlives its buffer.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer"}, {"top_frame_contains": "AudioMixer"}]}`

## 2. mip_streaming_texture_crash

42 users (14% of affected users), 62 reports.

After a memory_warning and a texture_quality_reduced step (high to medium, or medium to low), the StreamingThread in MipStreamer::UploadNextMip or TextureCache::Release crashes with an invalid memory access. This is 62 reports across all versions and both platforms, and it is a memory-pressure path that frees or drops texture entries while the uploader still references them. Check thread safety between quality reduction and the mip upload queue, and the release path for textures that are still in use.

Rule: `{"top_frame_contains": "TextureCache"}`

## 3. canyon_chunk_texture_crash

25 users (9% of affected users), 48 reports.

On app 2.4.0 only, the main thread crashes in TextureCache::Acquire > MaterialInstance::Bind > LevelStreamer::ActivateChunk while loading Canyon_03 chunks c6 to c8. This is 48 reports, mostly iOS and Android devices with 4 GB or less RAM, and it looks like a level-streaming bug for that chunk set. Check the texture references and load lifetimes for canyon_03 chunks, and whether 2.4.0 fixes or changes these chunks.

Rule: `{"top_frame_contains": "TextureCache", "last_breadcrumb_contains": "chunk_activate"}`

## 4. iap_purchase_callback

23 users (8% of affected users), 33 reports.

Crash on the main thread in StoreScreen::OnPurchaseComplete > PurchaseManager::DispatchResult when a billing result arrives, typically right after iap_purchase_started on a scene_load. This affects 33 reports, mostly iOS (dereference) and some Android (BillingBridge onResult), so it looks like a callback that uses a stale or null store screen. Check whether the store screen can be destroyed before the purchase result returns, and handle the result on a safe object.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. vulkan_pipeline_compile

22 users (8% of affected users), 39 reports.

Android-only SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) during VkPipelineCache::Compile, mostly at app_launch or in menus. This affects Adreno 610, 612, 730, 660 and 618 GPUs with the V@0502.0 driver, on Android 13 to 16 and 2.3.2 to 2.4.1. Check the pipeline cache handling and whether the cache is compiled with an unsupported feature or driver-specific state, and consider a driver-version-gated fallback.

Rule: `{"top_frame_contains": "VkPipelineCache"}`

## 6. navmesh_stack_overflow

19 users (7% of affected users), 29 reports.

Stack overflow (guard page hit) from recursive NavMesh::ExpandNode while in Harbour_02 at checkpoints 3 to 5. This affects 29 reports across iOS and Android. Check for unbounded recursion in ExpandNode on the Harbour_02 navmesh, a missing visited set, or a depth limit.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 7. cloud_save_assert

17 users (6% of affected users), 90 reports.

Assert::Fail fires on the main thread (SIGABRT) during SaveSerializer::ReadChunk right after cloud_save_downloaded, at launch or in the main menu. This is 90 reports on both platforms and both 2.4.0 and 2.4.1, so it points to a cloud save format or version mismatch, or an assert on a downloaded save that is unexpected. Check the cloud save schema and version handling on download, and what the assert condition is.

Rule: `{"top_frame_contains": "Assert::Fail"}`

## 8. json_reader_parse

7 users (2% of affected users), 7 reports.

A small group (7 reports, mostly iOS on older devices) where JsonReader::ParseValue dereferences a bad pointer on the main thread, often during garage menus or after ad_shown. Check the JSON parse path for null or freed values on malformed or partial responses.

Rule: `{"top_frame_contains": "JsonReader"}`

## 9. localization_lookup

5 users (2% of affected users), 5 reports.

A small group (5 reports) where Localization::Lookup dereferences an invalid string table pointer during the engine frame, mostly from settings menus. Check string table loading and language switching. The group is small and may partly be one-off.

Rule: `{"top_frame_contains": "Localization::Lookup"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 28 tool calls, 28.5s, $0.008. Stopped: finished.
