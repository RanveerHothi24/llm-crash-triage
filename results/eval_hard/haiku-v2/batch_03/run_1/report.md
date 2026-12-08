# Crash triage report

498 reports from 283 users, 9 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | vk_pipeline_compile_segv | 76 | 146 |
| 2 | texture_stream_canyon_oom | 53 | 96 |
| 3 | ios_memory_kill_citadel | 40 | 78 |
| 4 | navmesh_stack_overflow_harbour | 20 | 34 |
| 5 | purchase_complete_null_deref | 18 | 29 |
| 6 | gamepad_disconnect_poll | 15 | 20 |
| 7 | audio_voice_bg_fg | 14 | 22 |
| 8 | swapchain_resize_assert | 12 | 18 |
| 9 | cloud_save_chunk_assert | 5 | 25 |

## 1. vk_pipeline_compile_segv

76 users (27% of affected users), 146 reports.

Android Adreno (and some Mali) Vulkan driver segfaults inside vkCreateGraphicsPipelines via VkPipelineCache::Compile, mostly right after app_launch, across app 2.3.2 to 2.4.1 and Android 12 to 16. Check the pipeline cache creation and shader/pipeline compile path against the Adreno driver version (V@0502.0 is over-represented), and consider a fallback when compile fails.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 2. texture_stream_canyon_oom

53 users (19% of affected users), 96 reports.

Texture streaming crashes (TextureCache::Acquire and Release via MipStreamer::UploadNextMip) on Canyon_03 chunk activation, often after texture_quality_reduced steps and memory warnings. Affects iOS and Android, mostly 2.4.0. Check for mips or textures being freed or unloaded while the streamer still references them during quality downgrades and chunk activation.

Rule: `{"any_of": [{"frame_contains": "TextureCache"}, {"frame_contains": "MipStreamer"}], "none_of": [{"exception_contains": "OOM"}]}`

## 3. ios_memory_kill_citadel

40 users (14% of affected users), 78 reports.

iOS OOM kills (the OS terminated the process under memory pressure) on devices with 3GB RAM (iPhone XR, iPhone SE 2nd gen, iPad 9th gen), almost always during scene_load Citadel_02 after memory_warning. The stack location is incidental. Check Citadel_02 peak memory (particles, audio bank loading, physics) and reduce it on 3GB devices.

Rule: `{"exception_contains": "OOM"}`

## 4. navmesh_stack_overflow_harbour

20 users (7% of affected users), 34 reports.

Stack overflow from unbounded recursion in NavMesh::ExpandNode on Harbour_02 at checkpoints 3 to 5, on iOS and some Android. Check the recursion in NavMesh expansion for a missing visited set or depth limit, and the checkpoint-driven nav rebuild.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 5. purchase_complete_null_deref

18 users (6% of affected users), 29 reports.

Crash in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult when the billing result returns, after iap_purchase_started (season pass and gem packs). Likely the store screen or its state is gone when the purchase callback arrives. Check the callback lifetime and null checks in the billing result path, on both Android (BillingBridge) and iOS.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. gamepad_disconnect_poll

15 users (5% of affected users), 20 reports.

Bad access in GamepadDevice::Poll via InputRouter::Dispatch, right after controller_disconnected, on Android and iOS, mostly low-RAM devices. Check that the device entry is removed or invalidated safely when a controller disconnects while the input thread is polling.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 7. audio_voice_bg_fg

14 users (5% of affected users), 22 reports.

Bad access in VoiceBuffer::Read or AudioMixer::Render (MixVoices) on the audio thread, right after app_background/app_foreground or audio interruptions, on iOS (AURemoteIO) and Android (oboe). Check voice buffer lifetime across suspend and resume and audio session interruption handling.

Rule: `{"frame_contains": "AudioMixer::Render"}`

## 8. swapchain_resize_assert

12 users (4% of affected users), 18 reports.

Android SIGABRT from Assert::Fail in VkRenderer::RecreateSwapchain or Present, after window_resized: split_screen or orientation_changed. Affects Mali GPUs on Galaxy S10, Pixel 6 and Galaxy A14. Check swapchain recreation on split-screen and rotation events.

Rule: `{"message_contains": "Assertion failed", "frame_contains": "VkRenderer"}`

## 9. cloud_save_chunk_assert

5 users (2% of affected users), 25 reports.

SIGABRT from Assert::Fail in SaveSerializer::ReadChunk right after cloud_save_downloaded and menu_open: main, mostly on 3GB/4GB devices (Moto G Power, iPhone SE 2nd gen) on 2.4.0 and 2.4.1. Check the validation of cloud save chunks against data written by newer versions or partial downloads.

Rule: `{"frame_contains": "SaveSerializer::ReadChunk"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 9 turns, 28 tool calls, 32.7s, $0.012. Stopped: finished.
