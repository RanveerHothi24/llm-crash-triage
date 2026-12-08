# Crash triage report

501 reports from 323 users, 6 groups, 30 reports left unassigned.

| Rank | Group | Users | Reports |
| --- | --- | --- | --- |
| 1 | audio_voice_race_on_foreground | 117 | 179 |
| 2 | navmesh_stack_overflow | 62 | 96 |
| 3 | oom_low_ram_ios | 35 | 67 |
| 4 | gamepad_poll_disconnect | 34 | 51 |
| 5 | purchase_callback_crash | 24 | 36 |
| 6 | texture_cache_chunk_activate | 21 | 42 |

## 1. audio_voice_race_on_foreground

117 users (36% of affected users), 179 reports.

Audio render thread crashes in VoiceBuffer::Read or AudioMixer::MixVoices right after app_background then app_foreground. Voice buffers are likely freed or reset on resume while the audio callback is still running (AURemoteIO or oboe). Check audio session and stream teardown and restart synchronization.

Rule: `{"any_of": [{"top_frame_contains": "VoiceBuffer::Read"}, {"top_frame_contains": "AudioMixer::MixVoices"}]}`

## 2. navmesh_stack_overflow

62 users (19% of affected users), 96 reports.

Unbounded recursion in NavMesh::ExpandNode hits the stack guard page after Harbour_02 checkpoints cp3–cp5. It happens on all platforms and versions. Add a depth limit or make the search iterative, and check the Harbour_02 navmesh data.

Rule: `{"top_frame_contains": "NavMesh::ExpandNode"}`

## 3. oom_low_ram_ios

35 users (11% of affected users), 67 reports.

OS memory-pressure kills on 3GB iPhone XR, SE2 and iPad 9 (A12/A13), mostly after loading Citadel_02 and following memory warnings. The stack varies, so group by how the process died. Check the Citadel_02 memory footprint and texture budgets on low-RAM devices.

Rule: `{"exception_contains": "OOM_KILL"}`

## 4. gamepad_poll_disconnect

34 users (11% of affected users), 51 reports.

GamepadDevice::Poll dereferences an invalid device after controller_disconnected. Check that the device handle is cleared and Poll is guarded on disconnect.

Rule: `{"top_frame_contains": "GamepadDevice::Poll"}`

## 5. purchase_callback_crash

24 users (7% of affected users), 36 reports.

Main-thread crash in StoreScreen::OnPurchaseComplete when PurchaseManager::DispatchResult delivers a billing result. It follows iap_purchase_started on both platforms. Check for a null or destroyed store screen or stale callback context.

Rule: `{"top_frame_contains": "StoreScreen::OnPurchaseComplete"}`

## 6. texture_cache_chunk_activate

21 users (7% of affected users), 42 reports.

Version 2.4.0 only. TextureCache::Acquire crashes on the main thread during LevelStreamer chunk activation in Canyon_03 (chunks c6–c8). Likely a missing or evicted texture in that content or a streaming regression, since it is mostly fixed in 2.4.1.

Rule: `{"top_frame_contains": "TextureCache::Acquire"}`

---

Model claude-sonnet-5-5, prompt v2, effort medium. 4 turns, 15 tool calls, 16.5s, $0.075. Stopped: finished.
