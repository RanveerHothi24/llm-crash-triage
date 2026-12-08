# Crash triage report

498 reports from 283 users, 9 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | vk_pipeline_compile_segv | 76 | 146 |
| 2 | texture_stream_canyon_03 | 65 | 109 |
| 3 | ios_oom_citadel_02 | 39 | 65 |
| 4 | navmesh_harbour_stack_overflow | 20 | 34 |
| 5 | store_purchase_complete | 18 | 29 |
| 6 | gamepad_poll_controller | 15 | 20 |
| 7 | audio_mixer_background_resume | 14 | 22 |
| 8 | assert_swapchain_resize | 12 | 18 |
| 9 | assert_cloud_save_load | 5 | 25 |

## 1. vk_pipeline_compile_segv

76 users (27% of affected users), 146 reports.

Android-only SIGSEGV inside vkCreateGraphicsPipelines via VkPipelineCache::Compile, mostly right after app_launch, across Adreno and Mali-era devices on 2.3.2, 2.4.0 and 2.4.1 (146 reports, 76 users). Likely a pipeline-cache or shader-compile bug triggered by the Adreno Vulkan driver on warmup; check the pipeline cache load/compile path at launch and whether it's gated by driver version (V@0502.0 is common).

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 2. texture_stream_canyon_03

65 users (23% of affected users), 109 reports.

Crashes in the mip streaming path (TextureCache::Acquire and Release, MipStreamer::UploadNextMip) on iOS and Android while activating Canyon_03 chunks c6 to c8, usually after memory_warning or texture_quality_reduced (109 reports, 65 users; 13 of them end in OOM kills). Likely a race or use-after-free between texture release/quality downgrade and streaming uploads. Check texture quality reduction handling and chunk activation on Canyon_03, starting with 2.4.0 where it is most frequent.

Rule: `{"any_of": [{"top_frame_contains": "TextureCache::Acquire"}, {"top_frame_contains": "TextureCache::Release"}]}`

## 3. ios_oom_citadel_02

39 users (14% of affected users), 65 reports.

iOS devices with 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen) are killed by the OS under memory pressure while loading Citadel_02, after a memory_warning (65 reports, 39 users). The crash stack is incidental; this is a memory-footprint problem on the Citadel_02 level. Check peak memory on that scene and whether assets are released on memory warnings.

Rule: `{"exception_contains": "OOM"}`

## 4. navmesh_harbour_stack_overflow

20 users (7% of affected users), 34 reports.

Stack overflow from unbounded recursion in NavMesh::ExpandNode on Harbour_02, after checkpoints 3 to 5 (34 reports, 20 users, all iOS). Likely a recursive expansion without a depth limit or visited set on larger navmeshes. Check the recursion in NavMesh::ExpandNode and make it iterative or bounded.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 5. store_purchase_complete

18 users (6% of affected users), 29 reports.

SIGSEGV or bad access in StoreScreen::OnPurchaseComplete, dispatched through PurchaseManager::DispatchResult and the Android BillingBridge onResult callback, right after iap_purchase_started (29 reports, 18 users, both platforms). Likely the billing result is delivered to a store screen that has already been destroyed or is on the wrong thread. Check the purchase callback lifetime and thread hand-off.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. gamepad_poll_controller

15 users (5% of affected users), 20 reports.

Crashes in GamepadDevice::Poll on the input thread, right after controller_disconnected, on both platforms and mostly low-RAM devices (20 reports, 15 users). Likely a polled device handle is still in use after the controller is removed. Check the controller disconnect and reconnect path and device handle lifetime.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 7. audio_mixer_background_resume

14 users (5% of affected users), 22 reports.

Audio thread crashes in VoiceBuffer::Read and AudioMixer::Render after app_background and app_foreground, on both platforms (22 reports, 14 users). Likely voice buffers or the audio device are torn down on background or audio interruption while the mixer still reads them. Check the audio lifecycle on background, foreground and audio_interruption_began.

Rule: `{"frame_contains": "AudioMixer::Render"}`

## 8. assert_swapchain_resize

12 users (4% of affected users), 18 reports.

SIGABRT from an assertion in the Vulkan swapchain path (VkRenderer::RecreateSwapchain or VkRenderer::Present) after window_resized: split_screen or orientation_changed, Android only, mostly Mali GPUs (18 reports, 12 users). Likely the swapchain is not recreated correctly on resize or rotation. Check the resize handling and the extent assertion in RecreateSwapchain and Present.

Rule: `{"top_frame_contains": "Assert::Fail", "frame_contains": "VkRenderer"}`

## 9. assert_cloud_save_load

5 users (2% of affected users), 25 reports.

SIGABRT from an assertion in SaveSerializer::ReadChunk, right after cloud_save_downloaded and menu_open: main on app launch (25 reports, 5 users, mostly Moto G Power and iOS 18.5 devices with 4GB RAM or less). Likely a downloaded cloud save with a chunk the deserializer doesn't expect, and it may repeat each launch for the same user. Check cloud save validation and version handling in ReadChunk.

Rule: `{"top_frame_contains": "Assert::Fail", "frame_contains": "SaveSerializer", "breadcrumb_contains": "cloud_save_downloaded"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 28 tool calls, 33.6s, $0.010. Stopped: finished.
