# Crash triage report

500 reports from 326 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_buffer_crash | 105 | 151 |
| 2 | navmesh_expand_overflow | 54 | 81 |
| 3 | texture_cache_low_memory | 50 | 81 |
| 4 | vulkan_out_of_date_swapchain | 32 | 43 |
| 5 | gamepad_disconnect_poll | 24 | 35 |
| 6 | store_purchase_callback_crash | 21 | 30 |
| 7 | adreno_pipeline_compile_driver | 13 | 21 |
| 8 | oom_kill_low_ram | 8 | 17 |
| 9 | save_chunk_inv2_unrecognised | 6 | 26 |

## 1. audio_voice_buffer_crash

105 users (32% of affected users), 151 reports.

Audio mixer thread dereferences a bad voice buffer (VoiceBuffer::Read, called from AudioMixer::MixVoices) on the audio callback, with nearly all reports right after app_background then app_foreground and audio_focus_lost often present. Affects 2.3.2 through 2.4.1 on both iOS and Android, across all RAM sizes, so it is the largest group (151 reports, about 105 users). Check voice buffer lifetime across background/foreground and audio focus transitions, and whether buffers are freed while the mixer still holds them.

Rule: `{"thread": ["audio"], "any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_expand_overflow

54 users (17% of affected users), 81 reports.

NavMesh::ExpandNode recurses too deeply on the AI thread at Harbour_02 checkpoints 3 to 5, overflowing the thread stack (Android shows as stack guard page hit / SIGSEGV SEGV_ACCERR, iOS as stack overflow). Affects both platforms, mostly 2.4.0 and 2.4.1 players who reach Harbour_02. Check the recursion depth or termination condition in ExpandNode and whether the AI thread stack size is too small for the harbour navmesh.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. texture_cache_low_memory

50 users (15% of affected users), 81 reports.

TextureCache::Acquire and Release crash on the streaming or main thread, usually after a memory_warning and texture quality being dropped (high to medium to low), or during Canyon_03 chunk activation. Likely a texture entry freed or invalidated during quality downgrade while streaming still references it. Check the texture cache eviction path against the quality-reduction path, and check memory budgets on 4GB devices.

Rule: `{"top_frame_contains": "TextureCache"}`

## 4. vulkan_out_of_date_swapchain

32 users (10% of affected users), 43 reports.

On Android, the render thread aborts with an assertion that VK_ERROR_OUT_OF_DATE_KHR from Present or RecreateSwapchain is not handled. It follows orientation changes or split-screen window resizes, and affects Mali-GPU devices such as Galaxy A14, Pixel 6 and Pixel 8. Handle out-of-date results by recreating the swapchain instead of asserting, and test rotation and split-screen.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 5. gamepad_disconnect_poll

24 users (7% of affected users), 35 reports.

The input thread crashes in GamepadDevice::Poll right after controller_disconnected, meaning the device is probably released on disconnect while polling still holds a pointer to it. Affects both platforms, including 2.3.2 builds. Check the controller disconnect handler and whether the device list is updated under a lock before the poll.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 6. store_purchase_callback_crash

21 users (6% of affected users), 30 reports.

The main thread crashes in StoreScreen::OnPurchaseComplete, called from the Java BillingBridge onResult callback after iap_purchase_started. Likely the store screen has been destroyed or is null when the billing result arrives, for example if the purchase completes after navigating away. Check the callback's lifetime handling and whether it is dispatched to the main queue safely.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. adreno_pipeline_compile_driver

13 users (4% of affected users), 21 reports.

Android render thread segfaults inside vkCreateGraphicsPipelines in the Adreno Vulkan driver, via VkPipelineCache::Compile, on driver builds V@0502.0. Many reports occur at app_launch or the garage and settings menus. Likely a driver bug triggered by pipeline cache compilation. Check the pipeline cache creation path and consider a workaround or a driver-version-specific fallback for these Adreno builds.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 8. oom_kill_low_ram

8 users (2% of affected users), 17 reports.

iOS devices with 3GB RAM (iPhone XR, iPhone SE 2nd gen, iPad 9th gen) are killed by the OS under memory pressure, usually after a memory_warning and a scene load into Citadel_02. The crash frame is wherever allocation happened, so the stack is not the cause. Check peak memory on Citadel_02 for 3GB devices, and consider lowering asset budgets or shedding caches on memory warnings.

Rule: `{"exception_contains": "OOM"}`

## 9. save_chunk_inv2_unrecognised

6 users (2% of affected users), 26 reports.

On launch, after cloud_save_downloaded, the main thread asserts that save chunk 'INV2' is not recognised by SaveSerializer::ReadChunk. Likely a cloud save written by a newer or different build, or a corrupted save. Check save format versioning and make unknown chunks skip rather than assert, then check how the affected cloud saves were written.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 28 tool calls, 28.7s, $0.009. Stopped: finished.
