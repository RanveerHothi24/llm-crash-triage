# Crash triage report

501 reports from 323 users, 6 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_read_after_resume | 117 | 179 |
| 2 | navmesh_stack_overflow | 62 | 96 |
| 3 | citadel_low_ram_oom | 35 | 67 |
| 4 | gamepad_poll_disconnect | 34 | 51 |
| 5 | store_purchase_callback | 24 | 36 |
| 6 | canyon_chunk_texture_fault | 21 | 42 |

## 1. audio_voice_read_after_resume

117 users (36% of affected users), 179 reports.

Audio mixer reads a voice buffer on the audio callback thread (VoiceBuffer::Read, mostly via AudioMixer::MixVoices) with a dangling or uninitialised pointer; every crash follows an app_background/app_foreground cycle, and it hits both iOS (RemoteIO) and Android (Oboe) across app versions 2.3.2-2.4.1 and many devices. Check voice buffer lifetime across audio focus loss and resume, and whether buffers are freed when the app backgrounds. This is the largest group (179 reports, 117 users).

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_stack_overflow

62 users (19% of affected users), 96 reports.

NavMesh::ExpandNode recurses without a depth bound or visited set, so the thread stack overflows (guard page hit) during Harbour_02 checkpoints 3-5. Affects both platforms and mostly 2.4.0 and 2.4.1 on Android and iOS alike. Check the recursion in NavMesh::ExpandNode on large or cyclic navmesh graphs, and add an iterative approach or depth cap.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. citadel_low_ram_oom

35 users (11% of affected users), 67 reports.

On low-RAM iOS devices (iPhone XR, iPhone SE 2nd gen, iPad 9th gen, all 3 GB or less, A12/A13 GPUs) the OS kills the app under memory pressure while loading Citadel_02, usually right after a memory_warning. The stack top varies (LevelStreamer, ParticleSystem, TextureCache, UIRenderer), so the kill point is incidental. Check Citadel_02 peak memory budget and asset streaming on 3 GB devices, and reduce the working set when memory warnings fire.

Rule: `{"exception_contains": "OOM"}`

## 4. gamepad_poll_disconnect

34 users (11% of affected users), 51 reports.

The input thread polls a gamepad device in GamepadDevice::Poll after controller_disconnected, dereferencing a device object that was already released. Mostly Android (Redmi Note 10, Galaxy A52, Moto G Power) plus some iPhones with controllers connected. Check device teardown ordering on disconnect versus the input thread's poll loop.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. store_purchase_callback

24 users (7% of affected users), 36 reports.

The billing result callback (StoreScreen::OnPurchaseComplete -> PurchaseManager::DispatchResult, on Android through BillingBridge onResult) runs on the main thread after the store screen was left or during a purchase started from Canyon or Harbour scenes. It dereferences a released store or purchase object. Check the lifetime of StoreScreen and PurchaseManager relative to async billing callbacks, and guard against a null or destroyed receiver.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. canyon_chunk_texture_fault

21 users (7% of affected users), 42 reports.

Streaming Canyon_03 chunks (chunk_activate c6-c8) activates materials whose textures were evicted from TextureCache, and TextureCache::Acquire dereferences a stale or null handle on the main thread. Limited to version 2.4.0, both platforms, mostly devices with more than 4 GB RAM, so this is not a memory-pressure kill. Check the texture eviction path against the chunk activation path in LevelStreamer.

Rule: `{"top_frame_contains": "TextureCache::Acquire", "none_of": [{"exception_contains": "OOM"}]}`

---

Model claude-haiku-5-5, prompt v2, effort medium. 5 turns, 16 tool calls, 21.4s, $0.006. Stopped: finished.
