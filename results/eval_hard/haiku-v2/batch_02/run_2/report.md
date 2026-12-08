# Crash triage report

501 reports from 323 users, 6 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_buffer_crash | 117 | 179 |
| 2 | navmesh_expand_stack_overflow | 62 | 96 |
| 3 | low_ram_oom_kill | 35 | 67 |
| 4 | gamepad_disconnect_crash | 34 | 51 |
| 5 | store_purchase_callback_crash | 24 | 36 |
| 6 | canyon_texture_chunk_segv | 21 | 42 |

## 1. audio_voice_buffer_crash

117 users (36% of affected users), 179 reports.

Crashes on the audio thread inside AudioMixer::Render/MixVoices and VoiceBuffer::Read (SIGSEGV or bad access), 179 reports across iOS and Android, all versions. Every report ends right after app_background/app_foreground, and many follow audio_focus_lost, so a voice buffer is likely freed or reused while the mixer callback still reads it after an interruption. Check voice buffer lifetime and locking across background/foreground and audio focus changes, starting with the Oboe callback on Android and AURemoteIO on iOS.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_expand_stack_overflow

62 users (19% of affected users), 96 reports.

96 'Stack guard page hit' crashes from unbounded recursion in NavMesh::ExpandNode, all right after scene_load Harbour_02 at checkpoints cp3 to cp5. Affects both platforms and many devices, mostly Android, so it is not device-specific. Check the recursion in NavMesh::ExpandNode for a missing visited set or depth limit on the Harbour_02 navmesh data.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. low_ram_oom_kill

35 users (11% of affected users), 67 reports.

67 iOS reports where the OS killed the app under memory pressure, all on devices with 3 GB RAM or less (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, A12/A13 GPUs). They happen during or after scene_load Citadel_02, usually after a memory_warning. The stack top varies (LevelStreamer, ParticleSystem, TextureCache), so this is a memory budget problem, not a single code bug. Check Citadel_02 peak memory and asset budgets for low-RAM devices.

Rule: `{"exception_contains": "OOM"}`

## 4. gamepad_disconnect_crash

34 users (11% of affected users), 51 reports.

51 crashes in GamepadDevice::Poll on the input thread, nearly all right after controller_disconnected, mostly Android (Redmi Note 10, Galaxy A52, Moto G Power, Adreno GPUs). The likely cause is a gamepad device object freed on disconnect while the input poll still uses it. Check the disconnect path and make sure polling stops or re-checks the device handle.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. store_purchase_callback_crash

24 users (7% of affected users), 36 reports.

36 crashes in StoreScreen::OnPurchaseComplete > PurchaseManager::DispatchResult, on the main thread after iap_purchase_started (season_pass, gem packs, starter bundle). It affects both platforms, and the Android crashes land in the BillingBridge onResult JNI callback. Likely a purchase result delivered to a store screen that has already been closed or freed. Check the purchase callback's lifetime handling and whether the screen is still valid when the result arrives.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. canyon_texture_chunk_segv

21 users (7% of affected users), 42 reports.

42 SIGSEGV/bad-access crashes in TextureCache::Acquire > MaterialInstance::Bind > LevelStreamer::ActivateChunk, all app version 2.4.0, during chunk_activate of canyon_03 chunks c6 to c8. Likely a texture released or evicted while the level streamer still binds it. Check texture lifetime during canyon_03 chunk activation, and check whether 2.4.1 already fixed it.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 7 turns, 20 tool calls, 21.8s, $0.006. Stopped: finished.
