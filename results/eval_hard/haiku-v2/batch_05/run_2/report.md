# Crash triage report

499 reports from 290 users, 6 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_buffer_on_resume | 112 | 168 |
| 2 | texture_cache_streaming | 67 | 110 |
| 3 | store_purchase_callback | 23 | 33 |
| 4 | vulkan_pipeline_compile_adreno | 22 | 39 |
| 5 | navmesh_expand_stack_overflow | 19 | 29 |
| 6 | cloud_save_load_assert | 17 | 90 |

## 1. audio_voice_buffer_on_resume

112 users (39% of affected users), 168 reports.

The audio mixer callback thread (oboe/AAudio on Android, AudioToolbox on iOS) reads VoiceBuffer memory that is freed or invalidated, and the crashes cluster right after app_background/app_foreground, often after audio_focus_lost. Affects 168 reports across both platforms and all app versions 2.3.2 to 2.4.1, with no single device dominating. Check voice lifetime and buffer teardown on background, focus loss and resume, and whether the callback can run during that teardown.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. texture_cache_streaming

67 users (23% of affected users), 110 reports.

TextureCache::Acquire (and Release, on the StreamingThread mip uploader) dereferences a stale or evicted texture entry during level chunk activation (canyon_03 chunks c6 to c8) or mip upload. It typically follows memory_warning and texture_quality_reduced events, so it looks like an eviction race under memory pressure. Affects 110 reports, mostly iOS and mostly 2.4.0, and is over-represented on 3 to 4 GB RAM devices. Check the eviction path against in-flight chunk activation and the mip streamer's thread access.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 3. store_purchase_callback

23 users (8% of affected users), 33 reports.

The billing result callback calls StoreScreen::OnPurchaseComplete after the store screen or its pointer is no longer valid. It follows iap_purchase_started and a scene_load, and the Android crash runs through BillingBridge.onResult. Affects 33 reports, split between iOS and Android. Check the lifetime of the StoreScreen during purchase, and whether a scene change or a dismissed store leaves the callback pointing at a dead object.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 4. vulkan_pipeline_compile_adreno

22 users (8% of affected users), 39 reports.

The Adreno Vulkan driver segfaults inside vkCreateGraphicsPipelines when VkPipelineCache::Compile runs. Every report is Android, and every GPU is on driver V@0502.0, so the problem is likely that driver build. Affects 39 reports, mostly on 4 GB RAM devices such as the Moto G Power and Redmi Note 10, and mostly at app_launch. Check the pipeline cache contents and compile flags, and consider a workaround for this driver version.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 5. navmesh_expand_stack_overflow

19 users (7% of affected users), 29 reports.

NavMesh::ExpandNode recurses too deeply on Harbour_02 checkpoints 3 to 5, overflowing the thread stack (stack guard page hit). Affects 29 reports across both platforms. Check whether recursion is depth-bounded and whether the node expansion for this level's layout can loop or grow unbounded.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 6. cloud_save_load_assert

17 users (6% of affected users), 90 reports.

Save deserialization hits an assertion in SaveSerializer::ReadChunk when the player taps Continue after a cloud save was downloaded at app launch. It is a SIGABRT on the main thread, and every report has cloud_save_downloaded followed by menu_open: main. Affects 90 reports across both platforms, with 2.4.1 over-represented. Check the cloud save schema or version compatibility and whether a partially downloaded or merged save is being read.

Rule: `{"top_frame_contains": "Assert::Fail"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 21 tool calls, 22.8s, $0.006. Stopped: finished.
