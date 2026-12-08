# Crash triage report

498 reports from 283 users, 9 groups, 35 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | vk_pipeline_compile_android | 76 | 146 |
| 2 | texture_streaming_canyon_ios | 53 | 96 |
| 3 | ios_oom_low_ram_citadel | 40 | 78 |
| 4 | navmesh_stack_overflow_harbour | 20 | 34 |
| 5 | store_purchase_callback_crash | 18 | 29 |
| 6 | gamepad_poll_disconnect | 15 | 20 |
| 7 | audio_voice_buffer_background | 14 | 22 |
| 8 | assert_fail_split_screen_resize | 10 | 13 |
| 9 | assert_fail_save_deserialize | 5 | 25 |

## 1. vk_pipeline_compile_android

76 users (27% of affected users), 146 reports.

SIGSEGV inside vkCreateGraphicsPipelines / VkPipelineCache::Compile in the Adreno Vulkan driver, mostly right after app_launch. Affects Android (146 reports, about 76 users) across Adreno 610/612/618/730/660 GPUs and Android 12 to 16, spread across app versions 2.3.2 to 2.4.1. Check the pipeline cache load/compile path on launch and whether a corrupt or driver-incompatible cache is being reused.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 2. texture_streaming_canyon_ios

53 users (19% of affected users), 96 reports.

Texture mip streaming (TextureCache::Acquire / Release via MipStreamer::UploadNextMip) dereferences a freed or unloaded texture. It follows texture_quality_reduced breadcrumbs (high->medium, medium->low) and chunk_activate on Canyon_03 chunks c6 to c8. Affects about 96 reports across 53 users, mostly iOS (49) and Android (47), with 2.4.0 over-represented. Check the texture lifetime when quality is downgraded under memory pressure and when chunks deactivate during activation.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}], "none_of": [{"exception_contains": "OOM_KILL"}]}`

## 3. ios_oom_low_ram_citadel

40 users (14% of affected users), 78 reports.

iOS process killed by the OS under memory pressure (OOM_KILL, 78 reports). Devices are all 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen), and the process usually dies after a memory_warning during scene_load Citadel_02. The stack top varies (ParticleSystem, AudioBank, UIRenderer, PhysicsWorld), so look at total memory use during Citadel_02 load and the response to memory warnings rather than the top frame.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. navmesh_stack_overflow_harbour

20 users (7% of affected users), 34 reports.

Stack overflow (guard page hit) from recursive NavMesh::ExpandNode, always after checkpoint_reached on Harbour_02 (checkpoints cp3 to cp5). Affects 34 reports, mostly iOS (23), across 2.4.0 and 2.4.1. Check whether the navmesh expansion recursion has a depth bound and whether these harbour checkpoints produce a deep or cyclic graph.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 5. store_purchase_callback_crash

18 users (6% of affected users), 29 reports.

Crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult, after iap_purchase_started followed by a scene_load. Affects 29 reports across both platforms, with Android over-represented. Check whether the purchase result is delivered to a store screen that was already destroyed or changed scene, and whether the billing callback runs on the correct thread.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. gamepad_poll_disconnect

15 users (5% of affected users), 20 reports.

Input thread crash in GamepadDevice::Poll, almost always right after controller_disconnected. Affects 20 reports across both platforms, mostly low-RAM devices. Check whether the device handle is freed or left in the poll list when a controller disconnects.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 7. audio_voice_buffer_background

14 users (5% of affected users), 22 reports.

Bad-address read in VoiceBuffer::Read or AudioMixer::MixVoices (AudioToolbox and oboe render callbacks), always right after app_background and app_foreground. Affects 22 reports across about 14 users, both platforms. Check whether voice buffers are freed or reset during audio session interruption or route change and whether the render callback still uses them.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 8. assert_fail_split_screen_resize

10 users (4% of affected users), 13 reports.

Android SIGABRT from an assertion in VkRenderer::RecreateSwapchain, after window_resized: split_screen or orientation changes. Affects 13 reports across about 10 users, all Android, with Mali and Galaxy devices common. Check swapchain recreation when the window size changes in multi-window mode and whether the assertion is too strict.

Rule: `{"top_frame_contains": "Assert::Fail", "frame_contains": "RecreateSwapchain"}`

## 9. assert_fail_save_deserialize

5 users (2% of affected users), 25 reports.

SIGABRT from an assertion in SaveSerializer::ReadChunk, right after cloud_save_downloaded and at menu_open main. Affects 25 reports across both platforms, mostly low-RAM devices (Moto G Power, iPhone SE), and 2.4.1 is over-represented. Check the validation of downloaded cloud save chunks and what happens when a save from another version or device is read.

Rule: `{"top_frame_contains": "Assert::Fail", "frame_contains": "SaveSerializer"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 11 turns, 31 tool calls, 36.7s, $0.012. Stopped: finished.
