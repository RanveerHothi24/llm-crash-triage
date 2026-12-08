# Crash triage report

500 reports from 296 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_after_background | 107 | 157 |
| 2 | adreno_pipeline_cache_crash | 40 | 84 |
| 3 | oom_low_ram_ios | 30 | 58 |
| 4 | iap_purchase_callback | 24 | 37 |
| 5 | navmesh_stack_overflow | 22 | 31 |
| 6 | vk_out_of_date_swapchain | 19 | 27 |
| 7 | gamepad_disconnect | 16 | 24 |
| 8 | texture_streaming_race | 13 | 22 |
| 9 | save_chunk_INV2 | 10 | 45 |

## 1. audio_voice_after_background

107 users (36% of affected users), 157 reports.

The audio thread segfaults in VoiceBuffer::Read or AudioMixer::MixVoices right after app_foreground on both iOS and Android. Voices or buffers are probably released during background or an audio interruption or route change, while the mixer still reads them. Check the voice lifetime and synchronization on suspend/resume.

Rule: `{"thread": ["audio"]}`

## 2. adreno_pipeline_cache_crash

40 users (14% of affected users), 84 reports.

The render thread segfaults inside vulkan.adreno.so, called from vkCreateGraphicsPipelines in VkPipelineCache::Compile. It affects Adreno GPUs only, often right after app launch, so suspect a stale or corrupt pipeline cache blob or a driver bug. Check cache validation and invalidate the cache on driver version change.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. oom_low_ram_ios

30 users (10% of affected users), 58 reports.

The OS kills the process under memory pressure on iOS devices with 3GB or less (iPhone XR, SE 2, iPad 9). It follows memory warnings, mostly around the Citadel_02 scene load. The stack is arbitrary. Reduce the memory footprint or streaming budget for that scene on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. iap_purchase_callback

24 users (8% of affected users), 37 reports.

The main thread crashes in StoreScreen::OnPurchaseComplete, reached from PurchaseManager::DispatchResult via BillingBridge or the main queue. It follows iap_purchase_started on both platforms. Likely the store screen or its context was destroyed, or a null result, before the callback fired. Check the callback lifetime.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. navmesh_stack_overflow

22 users (7% of affected users), 31 reports.

The AI thread overflows the stack through recursive NavMesh::ExpandNode on Harbour_02, after checkpoints 3 to 5. Make the pathfinding iterative or add a depth limit, and check the navmesh data on that level.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 6. vk_out_of_date_swapchain

19 users (6% of affected users), 27 reports.

The render thread aborts with VK_ERROR_OUT_OF_DATE_KHR unhandled in Present/RecreateSwapchain. It happens on Android Mali devices after an orientation change or split-screen resize. Handle OUT_OF_DATE and SUBOPTIMAL by recreating the swapchain.

Rule: `{"message_contains": "OUT_OF_DATE"}`

## 7. gamepad_disconnect

16 users (5% of affected users), 24 reports.

The input thread crashes in GamepadDevice::Poll after controller_disconnected, a use-after-free of the device. Check the lifetime of the device object against hot-unplug events.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. texture_streaming_race

13 users (4% of affected users), 22 reports.

The streaming thread crashes in TextureCache::Acquire or Release right after a texture_quality_reduced event, following a memory warning. Probably a race between the quality downgrade evicting textures and the mip streamer still using them. Check locking and eviction.

Rule: `{"top_frame_contains": "TextureCache::"}`

## 9. save_chunk_INV2

10 users (3% of affected users), 45 reports.

The main thread asserts on startup when it reads an unknown 'INV2' chunk from a downloaded cloud save. It hits only ~10 users, repeatedly, on 2.4.x. Check the save format version and whether the serializer handles the new chunk type, and whether a bad save is being re-downloaded on every launch.

Rule: `{"message_contains": "INV2"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 20 tool calls, 22.4s, $0.080. Stopped: finished.
