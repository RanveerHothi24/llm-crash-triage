# Crash triage report

500 reports from 296 users, 9 groups, 15 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voicebuffer_read | 107 | 157 |
| 2 | adreno_pipeline_compile_segv | 40 | 84 |
| 3 | ios_memory_pressure_kill | 30 | 58 |
| 4 | iap_purchase_complete_crash | 24 | 37 |
| 5 | navmesh_stack_overflow_harbour | 22 | 31 |
| 6 | vk_swapchain_out_of_date | 19 | 27 |
| 7 | gamepad_disconnect_poll | 16 | 24 |
| 8 | texture_streaming_mem_pressure | 13 | 22 |
| 9 | save_chunk_inv2_assert | 10 | 45 |

## 1. audio_voicebuffer_read

107 users (36% of affected users), 157 reports.

The audio mixer reads a freed or invalidated voice buffer on the audio thread after the app goes to background and returns to foreground, most likely around audio session interruption or route change. It is the largest group at 157 reports across about 107 users, on both platforms and across all app versions. Check voice buffer lifetime across app_background/app_foreground and audio focus or route-change handling in the Oboe and AudioToolbox paths.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. adreno_pipeline_compile_segv

40 users (14% of affected users), 84 reports.

On Android Adreno GPUs with driver V@0502.0, the render thread segfaults inside vulkan.adreno.so during vkCreateGraphicsPipelines via VkPipelineCache::Compile, mostly at app launch. It affects 84 reports across 40 users on Moto G Power, Galaxy S22, A52, Redmi Note 10 and OnePlus 9. Check the pipeline cache load path and whether the driver version needs a workaround or a cache rebuild.

Rule: `{"top_frame_contains": "VkPipelineCache::Compile"}`

## 3. ios_memory_pressure_kill

30 users (10% of affected users), 58 reports.

The OS kills low-RAM iOS devices (3 GB or less, such as iPhone XR, SE 2nd gen and iPad 9th gen) under memory pressure while loading Citadel_02, usually after a memory_warning. The stack location is incidental, so the crash frames point to where the code happened to be. It affects 58 reports across 30 users. Check peak memory during Citadel_02 load, asset streaming budgets and how memory warnings are handled on 3 GB devices.

Rule: `{"exception_contains": "OOM"}`

## 4. iap_purchase_complete_crash

24 users (8% of affected users), 37 reports.

After an in-app purchase finishes, StoreScreen::OnPurchaseComplete crashes on the main thread while dispatching the billing result, on both iOS and Android. It affects 37 reports across 24 users, usually right after iap_purchase_started. Check the billing callback for a null or stale store screen reference when the screen is closed or the result arrives late.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 5. navmesh_stack_overflow_harbour

22 users (7% of affected users), 31 reports.

NavMesh::ExpandNode recurses without bound on the AI thread at Harbour_02 checkpoints 3 to 5, which overflows the stack. It affects 31 reports across 22 users on iOS and Android, across all versions. Check the recursion depth or termination condition in NavMesh::ExpandNode for the Harbour_02 navmesh data.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 6. vk_swapchain_out_of_date

19 users (6% of affected users), 27 reports.

On Android, the Vulkan renderer gets VK_ERROR_OUT_OF_DATE_KHR after an orientation change or split-screen resize and asserts instead of recreating the swapchain. It affects 27 reports across 19 users, all on Android Mali GPUs (mostly Galaxy A14 and Pixel 8). Check the swapchain recreation path in VkRenderer::Present and RecreateSwapchain for out-of-date results.

Rule: `{"message_contains": "VK_ERROR_OUT_OF_DATE"}`

## 7. gamepad_disconnect_poll

16 users (5% of affected users), 24 reports.

GamepadDevice::Poll on the input thread dereferences a controller object after the controller disconnects. It affects 24 reports across 16 users, almost all right after controller_disconnected. Check that the device list is updated and the poll loop is safe when a pad is removed mid-frame.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 8. texture_streaming_mem_pressure

13 users (4% of affected users), 22 reports.

The streaming thread crashes in TextureCache::Acquire and Release while MipStreamer uploads textures, right after memory_warning and texture_quality_reduced events. It affects 22 reports across 13 users, mostly on high-RAM devices. Check whether texture release during quality downgrade races with in-flight mip uploads.

Rule: `{"top_frame_contains": "TextureCache"}`

## 9. save_chunk_inv2_assert

10 users (3% of affected users), 45 reports.

The save serializer asserts with "chunk 'INV2' not recognised" while reading a cloud save right after cloud_save_downloaded at the main menu, so the app aborts on launch or menu open. It hits 45 reports across 10 users on both platforms, mostly 2.4.0 and 2.4.1. Check the save format change that introduced the INV2 chunk and whether older builds can read cloud saves written by newer ones.

Rule: `{"message_contains": "INV2"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 8 turns, 24 tool calls, 25.1s, $0.008. Stopped: finished.
