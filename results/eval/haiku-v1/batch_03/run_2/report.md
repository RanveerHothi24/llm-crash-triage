# Crash triage report

500 reports from 326 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voice_buffer_read | 82 | 103 |
| 2 | navmesh_expand_stack_overflow | 54 | 81 |
| 3 | texture_cache_memory_pressure | 48 | 79 |
| 4 | audio_mixer_mixvoices | 46 | 48 |
| 5 | vk_out_of_date_not_handled | 32 | 43 |
| 6 | gamepad_poll_disconnect | 24 | 35 |
| 7 | store_purchase_complete_crash | 21 | 30 |
| 8 | vk_pipeline_cache_compile | 13 | 21 |
| 9 | oom_kill_low_ram_citadel | 8 | 19 |
| 10 | save_chunk_inv2_unrecognised | 6 | 26 |

## 1. voice_buffer_read

82 users (25% of affected users), 103 reports.

SIGSEGV/EXC_BAD_ACCESS on the audio thread in VoiceBuffer::Read via AudioMixer::MixVoices, 103 reports across ~82 users on both iOS and Android, all versions 2.3.2 to 2.4.1. Every crash occurs right after app_background then app_foreground, which points to voice buffers being freed or invalidated across the suspend/resume cycle (audio_focus_lost is also common). Check buffer lifetime and ownership on background/foreground transitions and audio session interruption handling first.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. navmesh_expand_stack_overflow

54 users (17% of affected users), 81 reports.

Stack guard page hit in recursive NavMesh::ExpandNode on the AI thread, 81 reports, all on Harbour_02 at checkpoints 3 to 5. This looks like unbounded or cyclic recursion when expanding navmesh nodes on this level's graph, and the stack overflows. Check the recursion depth limit and visited-set handling in ExpandNode, and test the Harbour_02 navmesh data first.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_cache_memory_pressure

48 users (15% of affected users), 79 reports.

Crashes in TextureCache::Acquire and Release, mostly on the streaming thread, 79 reports across about 48 users, many on 4 GB+ devices. They follow memory_warning and texture_quality_reduced (high to medium to low) events, and often happen during Canyon_03 chunk activation. The likely cause is a use-after-free or stale reference when textures are evicted under memory pressure. Check eviction and refcounting in TextureCache, and how the quality downgrade interacts with chunk streaming.

Rule: `{"top_frame_contains": "TextureCache", "none_of": [{"message_contains": "under memory pressure"}]}`

## 4. audio_mixer_mixvoices

46 users (14% of affected users), 48 reports.

Audio-callback crash in AudioMixer::MixVoices (oboe/AAudio on Android, AURemoteIO on iOS), 48 reports, mostly Android mid-range devices. Like voice_buffer_read, every report follows an app_background/app_foreground cycle, so it is probably the same root cause seen from a different frame. Check the mixer's voice list access during the audio stream restart and fix it together with voice_buffer_read.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 5. vk_out_of_date_not_handled

32 users (10% of affected users), 43 reports.

SIGABRT on Android render thread: Assert::Fail fires because VK_ERROR_OUT_OF_DATE_KHR is not handled, 43 reports on Mali and Galaxy/Pixel devices. It is triggered by orientation_changed or window_resized to split screen. The renderer must recreate the swapchain on OUT_OF_DATE instead of asserting. Check Present and RecreateSwapchain handling of that result code first.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE_KHR"}`

## 6. gamepad_poll_disconnect

24 users (7% of affected users), 35 reports.

Input-thread crash in GamepadDevice::Poll, 35 reports, always right after controller_disconnected. The likely cause is that the device handle is used after disconnect without a null check or removal from the poll list. Check disconnect handling and device lifetime in GamepadDevice and InputRouter.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 7. store_purchase_complete_crash

21 users (6% of affected users), 30 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult and the Android BillingBridge onResult callback, 30 reports. It always follows iap_purchase_started, so the billing callback likely runs against a null or stale store screen. Check the callback lifetime, and whether the screen can be closed or the scene changed before the purchase result arrives.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 8. vk_pipeline_cache_compile

13 users (4% of affected users), 21 reports.

SIGSEGV on the Android render thread inside vkCreateGraphicsPipelines in the Adreno Vulkan driver, reached via VkPipelineCache::Compile, 21 reports. It happens on Adreno GPUs with driver 0502.0, mostly at app_launch or when opening the garage or settings menu. This is likely an Adreno driver bug triggered by pipeline cache compilation. Check the pipeline cache contents and try a driver workaround or a fallback that skips the cache.

Rule: `{"top_frame_contains": "VkPipelineCache"}`

## 9. oom_kill_low_ram_citadel

8 users (2% of affected users), 19 reports.

The OS kills the app under memory pressure on iPhone XR, iPhone SE and similar devices with 3 GB RAM, 17 reports. Almost every kill follows memory_warning, mostly on scene_load Citadel_02, and the top frames are ParticleSystem, AudioBank and LevelStreamer. Likely cause: the Citadel_02 memory budget is too high for 3 GB devices. Check the asset and particle budget for Citadel_02 and add low-RAM scaling.

Rule: `{"message_contains": "under memory pressure"}`

## 10. save_chunk_inv2_unrecognised

6 users (2% of affected users), 26 reports.

SIGABRT on the main thread at launch or main menu: the save deserializer asserts on an unknown 'INV2' chunk in a cloud-downloaded save, 26 reports from about 6 users. The cause is probably a save written by a newer or different build, or a corrupted cloud save. Check the save format version and chunk handling in save_serializer.cpp, and whether cloud sync is pulling incompatible saves.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 7 turns, 24 tool calls, 27.5s, $0.008. Stopped: finished.
