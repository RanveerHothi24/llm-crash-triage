# Crash triage report

498 reports from 283 users, 11 groups, 37 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | adreno_vk_pipeline_compile | 76 | 146 |
| 2 | ios_oom_low_ram | 40 | 78 |
| 3 | texture_cache_canyon_chunk | 26 | 54 |
| 4 | texture_cache_mipstreamer_race | 21 | 29 |
| 5 | navmesh_stack_overflow | 20 | 34 |
| 6 | purchase_complete_crash | 18 | 29 |
| 7 | gamepad_poll_disconnect | 15 | 20 |
| 8 | voicebuffer_after_foreground | 14 | 22 |
| 9 | texture_release_quality_reduce | 11 | 13 |
| 10 | swapchain_split_screen_assert | 9 | 11 |
| 11 | save_read_assert | 5 | 25 |

## 1. adreno_vk_pipeline_compile

76 users (27% of affected users), 146 reports.

SIGSEGV inside the Adreno Vulkan driver (vkCreateGraphicsPipelines) called from VkPipelineCache::Compile. Android only, Adreno GPUs, driver V@0502.0, all app versions. Check the pipeline cache data and shader compile path, and consider a driver workaround.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 2. ios_oom_low_ram

40 users (14% of affected users), 78 reports.

OS memory-pressure kills on 3GB iPhone XR, SE2 and iPad 9 devices, often right after the Citadel_02 scene load or repeated memory warnings. The top frame is arbitrary. Check Citadel_02 memory footprint and the memory budget on A12/A13 devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 3. texture_cache_canyon_chunk

26 users (9% of affected users), 54 reports.

Main-thread crash in TextureCache::Acquire via MaterialInstance::Bind during LevelStreamer::ActivateChunk for Canyon_03 chunks c6-c8. Only app 2.4.0, on both platforms. Check the material or texture assets for those chunks and the 2.4.0 streaming changes.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "LevelStreamer::ActivateChunk"}`

## 4. texture_cache_mipstreamer_race

21 users (7% of affected users), 29 reports.

Streaming-thread crash in TextureCache::Acquire from MipStreamer::UploadNextMip right after a texture_quality_reduced event following memory warnings. Likely a race between quality reduction freeing textures and mip uploads. Check the locking.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "frame_contains": "MipStreamer"}`

## 5. navmesh_stack_overflow

20 users (7% of affected users), 34 reports.

Stack guard page hit in NavMesh::ExpandNode, which looks like unbounded recursion. It happens around harbour_02 checkpoints cp3-cp5, on versions 2.4.0 and 2.4.1. Make the expansion iterative or bound the depth.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 6. purchase_complete_crash

18 users (6% of affected users), 29 reports.

Main-thread null or stale dereference in StoreScreen::OnPurchaseComplete via PurchaseManager::DispatchResult, after iap_purchase_started. Both platforms. Check the lifetime of the store screen when the billing callback arrives.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 7. gamepad_poll_disconnect

15 users (5% of affected users), 20 reports.

GamepadDevice::Poll crashes on a worker thread right after controller_disconnected. Probable use-after-free of the device object on disconnect. Add synchronisation between the disconnect handling and the poll thread.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. voicebuffer_after_foreground

14 users (5% of affected users), 22 reports.

The audio thread crashes in VoiceBuffer::Read or AudioMixer::MixVoices right after app_foreground, sometimes after an audio interruption. Voice buffers are probably released on background and not rebuilt. Check the audio session resume path.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 9. texture_release_quality_reduce

11 users (4% of affected users), 13 reports.

TextureCache::Release crashes after texture_quality_reduced, with the same trigger as the mip streamer race. Probably the same lifetime bug in the quality-downgrade path (double free or stale entry). Fix together with the mip race.

Rule: `{"top_frame_contains": "TextureCache::Release"}`

## 10. swapchain_split_screen_assert

9 users (3% of affected users), 11 reports.

Assertion in VkRenderer::RecreateSwapchain or Present after a split_screen window resize. Android only, mostly Mali GPUs. Handle the resize and surface extent change.

Rule: `{"top_frame_contains": "Assert::Fail", "breadcrumb_contains": "window_resized"}`

## 11. save_read_assert

5 users (2% of affected users), 25 reports.

Assertion in SaveSerializer::ReadChunk on the main thread at the main menu after cloud_save_downloaded. Only a few users (5) crash repeatedly, mostly on 2.4.1, which suggests corrupt or incompatible cloud saves. Check save validation and versioning.

Rule: `{"top_frame_contains": "Assert::Fail", "breadcrumb_contains": "cloud_save_downloaded"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 19 tool calls, 24.5s, $0.095. Stopped: finished.
