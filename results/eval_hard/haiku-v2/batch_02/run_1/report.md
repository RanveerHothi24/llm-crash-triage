# Crash triage report

501 reports from 323 users, 6 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | voice_buffer_read | 117 | 179 |
| 2 | navmesh_stack_overflow | 62 | 96 |
| 3 | ios_low_ram_oom_citadel | 35 | 67 |
| 4 | gamepad_poll_disconnect | 34 | 51 |
| 5 | store_purchase_callback | 24 | 36 |
| 6 | canyon_texture_chunk_crash | 21 | 42 |

## 1. voice_buffer_read

117 users (36% of affected users), 179 reports.

Audio thread crashes (EXC_BAD_ACCESS / SIGSEGV) in VoiceBuffer::Read or AudioMixer::MixVoices, always right after app_background then app_foreground, often with audio_focus_lost. Affects 179 reports from 117 users across iOS and Android and all app versions, including 2.3.2, so it predates this release. Check voice/mixer buffer lifetime across background and foreground transitions and audio session interruption handling, starting with the Thread-18/21/27 audio callback path.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_stack_overflow

62 users (19% of affected users), 96 reports.

Stack guard page hit (stack overflow) in NavMesh::ExpandNode, which recurses through itself on Harbour_02 after checkpoints 3, 4 or 5. Affects 96 reports across iOS and Android, mostly on 2.4.0 and 2.4.1. Check the recursion in NavMesh::ExpandNode for a missing visited set or depth limit, and reproduce by playing Harbour_02 past checkpoint 3.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. ios_low_ram_oom_citadel

35 users (11% of affected users), 67 reports.

iOS jetsam kills (Process terminated by the OS under memory pressure) on devices with 3GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12/A13 GPUs). They happen during scene_load Citadel_02 after memory_warning, with the stack landing in LevelStreamer::Tick, ParticleSystem::Update or TextureCache::Acquire. Affects 67 reports from 35 users. Check peak memory during Citadel_02 load, such as texture, audio bank and particle budgets, and add a low-RAM quality tier.

Rule: `{"exception_contains": "OOM"}`

## 4. gamepad_poll_disconnect

34 users (11% of affected users), 51 reports.

Input thread crashes in GamepadDevice::Poll via InputRouter::Dispatch, always right after controller_disconnected, and often after controller_connected. Affects 51 reports, mostly Android (Redmi Note 10, Galaxy A52, Adreno GPUs) and some iOS, across versions 2.3.2 to 2.4.1. Check whether the device handle or pointer is released on disconnect while the input thread still polls it.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. store_purchase_callback

24 users (7% of affected users), 36 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete, which calls PurchaseManager::DispatchResult and, on Android, the BillingBridge onResult JNI callback. It follows iap_purchase_started (season_pass and gem packs) and often happens on Canyon or Harbour scene loads. Affects 36 reports from 24 users, mostly 2.4.0 and 2.4.1. Check whether the purchase result is delivered after StoreScreen has been destroyed or is null, and whether a pending purchase is restored on relaunch.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. canyon_texture_chunk_crash

21 users (7% of affected users), 42 reports.

Main-thread SIGSEGV / EXC_BAD_ACCESS in TextureCache::Acquire, reached through MaterialInstance::Bind and LevelStreamer::ActivateChunk while streaming chunks canyon_03_c6, c7 or c8 after scene_load Canyon_03. Affects 42 reports from 21 users, all on version 2.4.0, across iOS and Android. Check texture eviction or unload racing with chunk activation in Canyon_03, which is likely a 2.4.0 regression.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 6 turns, 22 tool calls, 26.3s, $0.007. Stopped: finished.
