# Crash triage report

500 reports from 296 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_use_after_foreground | 107 | 157 |
| 2 | adreno_pipeline_compile_segv | 40 | 84 |
| 3 | ios_memory_pressure_kill | 30 | 58 |
| 4 | store_purchase_complete_crash | 24 | 37 |
| 5 | navmesh_expand_stack_overflow | 22 | 31 |
| 6 | swapchain_out_of_date | 19 | 27 |
| 7 | gamepad_poll_disconnect | 16 | 24 |
| 8 | texture_streaming_low_memory | 13 | 22 |
| 9 | save_chunk_inv2 | 10 | 45 |

## 1. audio_voice_use_after_foreground

107 users (36% of affected users), 157 reports.

The audio thread dereferences invalid voice buffers in VoiceBuffer::Read or AudioMixer::MixVoices. Nearly every report follows an app_background then app_foreground cycle, and some follow an audio route change or interruption. It affects both iOS and Android across all versions, so check voice and audio-session teardown and restore on resume. The group covers two top frames that look like one bug, so verify that before splitting it.

Rule: `{"thread": ["audio"], "any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. adreno_pipeline_compile_segv

40 users (14% of affected users), 84 reports.

The Vulkan driver segfaults inside vkCreateGraphicsPipelines during VkPipelineCache::Compile on the render thread, mostly right after app_launch or in settings and ad flows. It affects Android devices with Qualcomm Adreno GPUs (610/612/618/730/660) across app versions 2.3.2 to 2.4.1. Check the pipeline cache handling and whether a driver-specific workaround or a cache reset is needed for these Adreno driver versions.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. ios_memory_pressure_kill

30 users (10% of affected users), 58 reports.

iOS kills the process under memory pressure (OOM_KILL) on low-RAM devices (3GB or less, such as iPhone XR, SE 2nd gen and iPad 9th gen) while loading Citadel_02 after memory warnings. The stack location is not informative. Check peak memory during Citadel_02 load (audio bank, physics, particles, level streaming) and the response to memory_warning events.

Rule: `{"exception_contains": "OOM"}`

## 4. store_purchase_complete_crash

24 users (8% of affected users), 37 reports.

The main thread dereferences a bad pointer in StoreScreen::OnPurchaseComplete, reached through PurchaseManager::DispatchResult. It occurs right after iap_purchase_started, on both platforms. Check the purchase callback's lifetime, especially if the store screen is closed or reloaded before the billing result returns.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. navmesh_expand_stack_overflow

22 users (7% of affected users), 31 reports.

The AI thread overflows its stack in recursive NavMesh::ExpandNode during Harbour_02 checkpoints 3 to 5. It affects both platforms with a spread of devices. Check whether the node expansion recursion is unbounded or needs an iterative version or a larger AI thread stack.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 6. swapchain_out_of_date

19 users (6% of affected users), 27 reports.

Android render thread asserts when VK_ERROR_OUT_OF_DATE_KHR is returned during swapchain recreation, after orientation changes or split-screen window resizes. It affects Android only, mostly Mali GPUs on Galaxy A14 and Pixel devices. Check that the renderer handles out-of-date results by recreating the swapchain rather than asserting.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE_KHR"}`

## 7. gamepad_poll_disconnect

16 users (5% of affected users), 24 reports.

The input thread crashes in GamepadDevice::Poll right after a controller disconnects. It affects iOS and Android users with controllers. Check that device handles are cleared or guarded when a controller is removed, and that polling skips disconnected devices.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. texture_streaming_low_memory

13 users (4% of affected users), 22 reports.

The streaming thread crashes in TextureCache::Acquire and Release during MipStreamer uploads after texture quality is reduced under memory pressure (high to medium to low). Check the texture lifetime when quality drops and whether in-flight mip uploads are cancelled first. Some of these sessions also end in OS memory kills.

Rule: `{"thread": ["streaming"], "top_frame_contains": "TextureCache"}`

## 9. save_chunk_inv2

10 users (3% of affected users), 45 reports.

The save deserializer asserts on an unrecognised 'INV2' chunk after a cloud save is downloaded, so the game aborts on the main thread during menu open at launch. It affects about 10 users on iOS and Android, including Android 12 and iOS 17.6 devices. Check the cloud save format and version handling, and whether a newer save version is being written or read by an older client.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 25 tool calls, 25.6s, $0.008. Stopped: finished.
