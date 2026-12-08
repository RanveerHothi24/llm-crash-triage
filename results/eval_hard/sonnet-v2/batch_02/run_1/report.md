# Crash triage report

501 reports from 323 users, 6 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_mixer_resume_race | 117 | 179 |
| 2 | navmesh_recursion_overflow | 62 | 96 |
| 3 | oom_low_ram_ios | 35 | 67 |
| 4 | gamepad_disconnect_poll | 34 | 51 |
| 5 | purchase_callback_crash | 24 | 36 |
| 6 | texture_cache_canyon_chunk | 21 | 42 |

## 1. audio_mixer_resume_race

117 users (36% of affected users), 179 reports.

Audio render thread crashes in AudioMixer::MixVoices or VoiceBuffer::Read right after app_background then app_foreground. It affects both platforms and all versions. Likely voice buffers are freed or invalid when audio resumes, so check lifecycle and locking between the audio callback and resume.

Rule: `{"any_of": [{"frame_contains": "VoiceBuffer::Read"}, {"frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_recursion_overflow

62 users (19% of affected users), 96 reports.

Stack overflow from recursive NavMesh::ExpandNode on Harbour_02 after checkpoints cp3-cp5. It affects both platforms and all versions. Add a recursion depth limit or make the search iterative.

Rule: `{"frame_contains": "NavMesh::ExpandNode"}`

## 3. oom_low_ram_ios

35 users (11% of affected users), 67 reports.

OS memory-pressure kills on iOS devices with 3GB RAM (XR, SE2, iPad 9). They happen after the Citadel_02 load or a memory warning, and the stack is incidental. Check Citadel_02 memory footprint and texture/audio budgets for 3GB devices.

Rule: `{"exception_contains": "OOM"}`

## 4. gamepad_disconnect_poll

34 users (11% of affected users), 51 reports.

Input thread crashes in GamepadDevice::Poll right after controller_disconnected. Likely the device object is freed while the input thread still polls it. Check the disconnect handler's lifetime and synchronization.

Rule: `{"frame_contains": "GamepadDevice::Poll"}`

## 5. purchase_callback_crash

24 users (7% of affected users), 36 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete when the billing result callback arrives after iap_purchase_started. Likely the callback runs on a destroyed or stale StoreScreen, such as after a scene change. Check callback lifetime and null guards.

Rule: `{"frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. texture_cache_canyon_chunk

21 users (7% of affected users), 42 reports.

Main-thread null or invalid pointer in TextureCache::Acquire through MaterialInstance::Bind during Canyon_03 chunk activation (c6-c8). It is almost entirely on version 2.4.0, so it is likely a regression fixed in 2.4.1. Check texture cache eviction and handle validity during chunk streaming.

Rule: `{"frame_contains": "TextureCache::Acquire"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 5 turns, 18 tool calls, 18.1s, $0.091. Stopped: finished.
