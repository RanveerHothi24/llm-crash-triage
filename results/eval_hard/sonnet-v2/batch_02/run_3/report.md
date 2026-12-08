# Crash triage report

501 reports from 323 users, 6 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_mixer_after_background | 117 | 179 |
| 2 | navmesh_recursion_harbour02 | 62 | 96 |
| 3 | ios_lowram_oom | 35 | 67 |
| 4 | gamepad_disconnect_poll | 34 | 51 |
| 5 | iap_purchase_callback | 24 | 36 |
| 6 | texturecache_canyon_chunk | 21 | 42 |

## 1. audio_mixer_after_background

117 users (36% of affected users), 179 reports.

Audio-thread crashes in AudioMixer::MixVoices/VoiceBuffer::Read (same stack, different inlining) right after app_background→app_foreground. Likely voice buffers are freed or reset on backgrounding while the audio callback is still mixing. Affects all platforms and versions; check the lifecycle/audio-focus handling and voice buffer lifetime.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_recursion_harbour02

62 users (19% of affected users), 96 reports.

Stack overflow from recursive NavMesh::ExpandNode in Harbour_02 after checkpoints cp3–cp5. It hits all platforms and versions. Make the expansion iterative or add a depth limit, and check the Harbour_02 navmesh data.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. ios_lowram_oom

35 users (11% of affected users), 67 reports.

OS memory-pressure kills on 3GB iOS devices (iPhone XR, SE 2, iPad 9) in or after Citadel_02, with memory warnings beforehand. The stacks are arbitrary. Reduce the memory footprint of Citadel_02, including textures, audio banks and particles, on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. gamepad_disconnect_poll

34 users (11% of affected users), 51 reports.

Input-thread crash in GamepadDevice::Poll right after controller_disconnected. Likely a use-after-free or race when the device is removed during polling. Affects all platforms and versions.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. iap_purchase_callback

24 users (7% of affected users), 36 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete when the billing result is dispatched, after iap_purchase_started. Likely a stale or destroyed store screen, or a null result. Affects both platforms. Check the callback lifetime and null handling.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. texturecache_canyon_chunk

21 users (7% of affected users), 42 reports.

Main-thread invalid dereference in TextureCache::Acquire via MaterialInstance::Bind during Canyon_03 chunk activation (c6–c8). It is almost entirely in 2.4.0 and appears fixed or reduced in 2.4.1. Check texture handle validity during chunk streaming.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 6 turns, 18 tool calls, 21.5s, $0.086. Stopped: finished.
