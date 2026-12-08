# Crash triage report

499 reports from 290 users, 7 groups, 0 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_buffer_after_background | 112 | 168 |
| 2 | texture_streamer_low_memory | 67 | 110 |
| 3 | engine_frame_null_deref | 30 | 30 |
| 4 | iap_purchase_callback | 23 | 33 |
| 5 | adreno_vulkan_pipeline_compile | 22 | 39 |
| 6 | navmesh_recursion_overflow | 19 | 29 |
| 7 | cloud_save_assert | 17 | 90 |

## 1. audio_voice_buffer_after_background

112 users (39% of affected users), 168 reports.

Null or bad-pointer dereferences in VoiceBuffer::Read and AudioMixer::MixVoices (oboe/AAudio and AudioToolbox callbacks). Every report ends with app_background then app_foreground, and many follow audio_focus_lost. Likely the audio callback keeps reading voice buffers that are freed or invalidated while suspended. Largest group (168 reports, 112 users), spread across Android and iOS, versions 2.3.2 to 2.4.1. Check buffer lifetime across background/foreground transitions and audio focus changes.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. texture_streamer_low_memory

67 users (23% of affected users), 110 reports.

Crashes in TextureCache::Acquire/Release on the streaming thread or during Canyon_03 chunk activation, usually right after a memory_warning and texture_quality_reduced (high->medium->low). Likely a use-after-free or race between the mip streamer and the quality downgrade. Affects both platforms and all RAM sizes, with a 2.4.0 concentration. Check the texture eviction path against the memory-warning handler first, then the LevelStreamer chunk activation in canyon_03_c6-c8.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 3. engine_frame_null_deref

30 users (10% of affected users), 30 reports.

Main-thread null or bad-pointer dereferences inside Engine::RunFrame in a mixed set of subsystems: JsonReader::ParseValue, Localization::Lookup, ReplayRecorder::Flush, PhotoMode::Capture, AchievementService::Sync, Telemetry::Enqueue, LeaderboardView::Refresh, HapticsDriver::Play and AdBridge::OnClosed. These are mostly one-off reports with no shared breadcrumb, so they may be a shared corrupted frame or engine state, or a few separate bugs. Check for a common allocator or heap-corruption issue first, and treat this as the leftover bucket to re-triage after the main fixes ship.

Rule: `{"thread": ["main"], "frame_contains": "Engine::RunFrame", "none_of": [{"top_frame_contains": "Assert::Fail"}, {"top_frame_contains": "NavMesh::ExpandNode"}, {"top_frame_contains": "StoreScreen::OnPurchaseComplete"}, {"top_frame_contains": "VkPipelineCache::Compile"}, {"frame_contains": "TextureCache::Acquire"}, {"frame_contains": "AudioMixer::MixVoices"}, {"frame_contains": "VoiceBuffer::Read"}]}`

## 4. iap_purchase_callback

23 users (8% of affected users), 33 reports.

Bad-pointer dereference in StoreScreen::OnPurchaseComplete, reached through PurchaseManager::DispatchResult and the billing callback (Java BillingBridge on Android, main-queue dispatch on iOS). Always follows iap_purchase_started, so it is likely the store screen or purchase object is freed before the async result arrives. Check the lifetime of the store screen and purchase state across the billing callback.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. adreno_vulkan_pipeline_compile

22 users (8% of affected users), 39 reports.

SIGSEGV inside the Adreno Vulkan driver during vkCreateGraphicsPipelines from VkPipelineCache::Compile, mostly on app_launch or early scene load. Concentrated on Adreno 610/612/618/730 with the V@0502.0 driver and on low-RAM Android devices (Moto G Power, Redmi Note 10, Galaxy A52). Check the pipeline cache load and warm-up path, and test on those driver versions.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 6. navmesh_recursion_overflow

19 users (7% of affected users), 29 reports.

Stack overflow (guard page hit) from unbounded recursion in NavMesh::ExpandNode on Harbour_02, after checkpoint_reached harbour_02_cp3 to cp5. Affects iOS and Android across versions. Check the expansion termination condition and the visited-node tracking for this checkpoint's navmesh.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 7. cloud_save_assert

17 users (6% of affected users), 90 reports.

SIGABRT from Assert::Fail (SaveSerializer::ReadChunk) on the main thread, right after cloud_save_downloaded and before the main menu. Only 17 users, so a few users are hitting it repeatedly. Likely a cloud save downloaded from another device or version fails a validity assertion. Check save schema and version compatibility in the cloud-download path, and whether the assert should be a recoverable error.

Rule: `{"top_frame_contains": "Assert::Fail"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 12 turns, 34 tool calls, 41.2s, $0.012. Stopped: finished.
