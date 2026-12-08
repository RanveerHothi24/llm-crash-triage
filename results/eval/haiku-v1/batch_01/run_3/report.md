# Crash triage report

500 reports from 296 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voice_buffer_read | 86 | 105 |
| 2 | audio_mixer_mixvoices | 45 | 52 |
| 3 | adreno_pipeline_compile | 40 | 84 |
| 4 | low_memory_oom | 30 | 58 |
| 5 | store_purchase_null_deref | 24 | 37 |
| 6 | navmesh_stack_overflow | 22 | 31 |
| 7 | swapchain_out_of_date | 19 | 27 |
| 8 | gamepad_poll_crash | 16 | 24 |
| 9 | texture_streaming_crash | 13 | 22 |
| 10 | save_chunk_inv2 | 10 | 45 |

## 1. voice_buffer_read

86 users (29% of affected users), 105 reports.

AudioMixer's voice buffer read (VoiceBuffer::Read on the audio thread) dereferences freed or invalid memory, and every report shows an app background/foreground cycle just before the crash, so it is likely a teardown race on audio voices during app suspend/resume. Affects about 86 users on both iOS and Android across 2.3.2 to 2.4.1. Check voice lifetime and audio session handling on foreground, including audio_focus_lost events.

Rule: `{"top_frame_contains": "VoiceBuffer::Read"}`

## 2. audio_mixer_mixvoices

45 users (15% of affected users), 52 reports.

A sibling of voice_buffer_read: the audio render callback faults inside AudioMixer::MixVoices (via AURemoteIO on iOS and oboe/AAudio on Android), again right after app_foreground. Likely the same voice/stream lifetime race, possibly reached through a different path. Check it together with voice_buffer_read, and check audio_route_changed and audio_interruption_began handling.

Rule: `{"top_frame_contains": "AudioMixer::MixVoices"}`

## 3. adreno_pipeline_compile

40 users (14% of affected users), 84 reports.

Android Adreno GPUs (610, 612, 618, 730, 660) segfault inside vkCreateGraphicsPipelines when VkPipelineCache::Compile runs, mostly at app_launch on the render thread. Likely a pipeline cache that is corrupt or incompatible with the driver version, or a driver bug. Check cache invalidation on driver or app update, and whether the cache is written while still in use. Affects about 40 users on Android.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 4. low_memory_oom

30 users (10% of affected users), 58 reports.

iOS devices with 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12/A13 GPUs) are killed by the OS under memory pressure. Almost all of these happen on scene_load Citadel_02 after memory_warning events, with crashes in PhysicsWorld::Step, AudioBank::Load and ParticleSystem::Update. Check peak memory on Citadel_02 and whether memory warnings shed caches and streamed assets.

Rule: `{"exception_contains": "OOM"}`

## 5. store_purchase_null_deref

24 users (8% of affected users), 37 reports.

StoreScreen::OnPurchaseComplete dereferences a null or stale pointer when the billing result is dispatched back on the main queue. It happens after iap_purchase_started, often when the scene or store context has changed (Canyon, Tutorial, Harbour). Affects both platforms. Check whether the store screen can be destroyed before the purchase callback fires, and add a guard or weak reference.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. navmesh_stack_overflow

22 users (7% of affected users), 31 reports.

NavMesh::ExpandNode recurses until the AI thread's stack guard page is hit, always on Harbour_02 at checkpoints 3 to 5. Likely unbounded recursion on certain navmesh graphs. Affects both platforms. Check the recursion depth limit and the visited-node tracking in ExpandNode, and replay the Harbour_02 checkpoint 3 to 5 navmesh.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 7. swapchain_out_of_date

19 users (6% of affected users), 27 reports.

Android render thread asserts on VK_ERROR_OUT_OF_DATE_KHR during swapchain present or recreate, unhandled, and always follows an orientation change or split-screen window resize. Affects Android only, mostly Mali GPUs, and about 19 users. Check that VkRenderer handles out-of-date swapchains by recreating and not asserting, and test rotation and split-screen.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 8. gamepad_poll_crash

16 users (5% of affected users), 24 reports.

The input thread crashes in GamepadDevice::Poll right after controller_disconnected, using a stale device handle, on both iOS and Android. Check that the device list is updated and that Poll handles removed controllers safely.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 9. texture_streaming_crash

13 users (4% of affected users), 22 reports.

The streaming thread faults in TextureCache::Acquire or Release during mip upload, right after texture_quality_reduced events triggered by memory warnings. Likely a race between texture eviction and streaming under memory pressure. Check synchronisation between quality reduction and the streaming thread.

Rule: `{"top_frame_contains": "TextureCache"}`

## 10. save_chunk_inv2

10 users (3% of affected users), 45 reports.

Loading a cloud save fails an assertion on an unrecognised 'INV2' chunk in save_serializer.cpp (SaveSerializer::ReadChunk), so the app aborts on the main thread at the menu right after cloud_save_downloaded. Likely a save format or version mismatch between what the cloud holds and what 2.4.x reads, or a corrupt upload. Affects both platforms, mostly 2.4.0 and 2.4.1. Check the cloud save format version and whether the serializer handles unknown chunks gracefully.

Rule: `{"message_contains": "chunk 'INV2' not recognised"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 5 turns, 20 tool calls, 21.7s, $0.006. Stopped: finished.
