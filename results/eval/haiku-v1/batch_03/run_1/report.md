# Crash triage report

500 reports from 326 users, 10 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_buffer_crash | 105 | 151 |
| 2 | navmesh_expand_stack_overflow | 54 | 81 |
| 3 | texture_streaming_low_memory | 50 | 81 |
| 4 | vk_swapchain_out_of_date_unhandled | 32 | 43 |
| 5 | gamepad_poll_disconnect | 24 | 35 |
| 6 | store_purchase_callback | 21 | 30 |
| 7 | vk_pipeline_compile_adreno | 13 | 21 |
| 8 | low_memory_os_kill | 8 | 12 |
| 9 | save_chunk_inv2_unrecognised | 6 | 26 |
| 10 | particle_system_oom | 5 | 5 |

## 1. audio_voice_buffer_crash

105 users (32% of affected users), 151 reports.

AudioMixer reads freed or invalid voice buffers on the audio thread (VoiceBuffer::Read, AudioMixer::MixVoices, called from Render and the Oboe/AudioToolbox callback). Every report shows app_background then app_foreground, often with audio_focus_lost, so voices are likely torn down on resume while the mix callback still uses them. Affects both platforms across 2.3.2 to 2.4.1 (151 reports, about 105 users). Check voice lifetime and audio focus or resume handling first, and check whether the 2.4.0 change set touched the voice pool.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_expand_stack_overflow

54 users (17% of affected users), 81 reports.

NavMesh::ExpandNode recurses too deeply on the AI thread, causing a stack overflow (stack guard page hit). It occurs almost only on Harbour_02 at checkpoints 3 to 5 (81 reports, about 54 users, mostly Android and some iOS). Check the recursion in ExpandNode for a missing depth bound or visited set, and test pathing on Harbour_02 cp3 to cp5.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_streaming_low_memory

50 users (15% of affected users), 81 reports.

Texture streaming crashes in TextureCache::Acquire and TextureCache::Release (MipStreamer::UploadNextMip) after memory warnings and texture quality drops (high to medium to low). Most hits are on Canyon_03 chunk activation (c6 to c8). It affects about 50 users on both platforms, mostly 2.4.0. Check invalid texture handles after quality downgrade and eviction races between streaming and release.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 4. vk_swapchain_out_of_date_unhandled

32 users (10% of affected users), 43 reports.

The renderer asserts on VK_ERROR_OUT_OF_DATE_KHR during Present or RecreateSwapchain and does not recreate the swapchain. The trigger is orientation changes or split-screen window resizes. It is Android only, mostly Mali GPUs, on about 32 users. Check the swapchain recreate path for out-of-date and suboptimal results on rotation and resize.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE_KHR"}`

## 5. gamepad_poll_disconnect

24 users (7% of affected users), 35 reports.

GamepadDevice::Poll on the input thread dereferences a stale device handle, following controller_disconnected events during play. It is spread across both platforms and about 24 users. Check that the device handle is cleared or validated when a controller disconnects, and test hot-unplug mid-match.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. store_purchase_callback

21 users (6% of affected users), 30 reports.

The billing result callback in StoreScreen::OnPurchaseComplete dereferences a null or stale store screen after an IAP purchase finishes, through the Java BillingBridge onResult call on the main thread. It follows iap_purchase_started and affects about 21 users on both platforms. Check the callback's lifetime and null-check the screen pointer when the user has left the store before billing returns.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. vk_pipeline_compile_adreno

13 users (4% of affected users), 21 reports.

A crash inside the Adreno Vulkan driver's vkCreateGraphicsPipelines, called from VkPipelineCache::Compile on the render thread at app launch or from the garage and settings menus. It is Android only, on Adreno GPUs with driver 0502.0 builds. About 13 users are affected. Check the pipeline cache warm-up and compile timing, and test with the Adreno driver version in question.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. low_memory_os_kill

8 users (2% of affected users), 12 reports.

The OS kills the app under memory pressure on 3 GB iOS devices (iPhone XR, SE 2nd gen, iPad 9th gen). Most hits come after a memory warning during the Citadel_02 scene load, in AudioBank::Load, LevelStreamer::Tick, and similar. About 8 users are affected. Check the memory budget for Citadel_02 on 3 GB devices and reduce peak load or texture and audio residency.

Rule: `{"message_contains": "memory pressure"}`

## 9. save_chunk_inv2_unrecognised

6 users (2% of affected users), 26 reports.

The save deserializer asserts on an 'INV2' chunk it does not recognise during launch or main menu, right after a cloud save download. This is likely a save written by a newer or different build, or a corrupted cloud save. Affects about 6 users, with both platforms and mostly 2.4.0. Check save format versioning and cloud save validation before load.

Rule: `{"message_contains": "INV2"}`

## 10. particle_system_oom

5 users (2% of affected users), 5 reports.

ParticleSystem::Update on the main thread is killed by the OS for memory pressure on 3 GB iPhones (XR, SE class), in the Citadel_02 scene after a memory warning. About 5 users are affected. Check particle budget and pool size on Citadel_02 for low-RAM devices.

Rule: `{"top_frame_contains": "ParticleSystem::Update"}`

---

Model claude-haiku-5-5, prompt v1, effort medium. 8 turns, 27 tool calls, 32.1s, $0.010. Stopped: finished.
