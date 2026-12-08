"""Synthetic crash reports for a made-up mobile game, with known root causes.

Every report comes from one cause, so the labels are exact. Some causes are
built to fool simple signature grouping on purpose:
  - two different bugs crash in the same top frame (TextureCache::Acquire)
  - one bug (iOS OOM kills) shows up under lots of different top frames
  - two unrelated asserts both have Assert::Fail as the first game frame
  - the audio and Vulkan bugs each crash in two different places
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Callable

from .models import CrashReport

# ---------------------------------------------------------------- devices

# (name, gpu family, ram in MB)
IOS_DEVICES = [
    ("iPhone XR", "Apple A12 GPU", 3072),
    ("iPhone SE (2nd gen)", "Apple A13 GPU", 3072),
    ("iPad (9th gen)", "Apple A13 GPU", 3072),
    ("iPhone 11", "Apple A13 GPU", 4096),
    ("iPhone 12", "Apple A14 GPU", 4096),
    ("iPhone 13", "Apple A15 GPU", 4096),
    ("iPhone 14 Pro", "Apple A16 GPU", 6144),
    ("iPhone 15", "Apple A16 GPU", 6144),
    ("iPhone 16 Pro", "Apple A18 Pro GPU", 8192),
]
IOS_WEIGHTS = [8, 6, 5, 12, 14, 16, 12, 15, 12]
IOS_VERSIONS = ["16.7", "17.6", "18.5", "26.1"]
IOS_VERSION_WEIGHTS = [5, 15, 35, 45]

ANDROID_DEVICES = [
    ("Pixel 6", "Mali-G78", 8192),
    ("Pixel 8", "Mali-G715", 8192),
    ("Galaxy S10", "Mali-G76", 8192),
    ("Galaxy A14", "Mali-G52", 4096),
    ("Galaxy S22", "Adreno 730", 8192),
    ("Galaxy A52", "Adreno 618", 6144),
    ("Redmi Note 10", "Adreno 612", 4096),
    ("OnePlus 9", "Adreno 660", 8192),
    ("Moto G Power", "Adreno 610", 4096),
]
ANDROID_WEIGHTS = [10, 10, 6, 14, 12, 14, 12, 8, 14]
ANDROID_VERSIONS = ["12", "13", "14", "15", "16"]
ANDROID_VERSION_WEIGHTS = [10, 15, 25, 30, 20]

# the shader bug is tied to the driver, not the phone
ADRENO_DRIVERS = ["V@0502.0", "V@0615.65", "V@0676.32"]
ADRENO_DRIVER_WEIGHTS = [30, 40, 30]
MALI_DRIVERS = ["r38p1", "r44p0", "r47p0"]

APP_VERSIONS = ["2.3.2", "2.4.0", "2.4.1"]
APP_VERSION_WEIGHTS = [15, 45, 40]
LINE_SHIFT = {"2.3.2": 0, "2.4.0": 9, "2.4.1": 11}

LEVELS = ["Tutorial", "Harbour_01", "Harbour_02", "Canyon_01", "Canyon_03", "Citadel_02"]
BENIGN_BREADCRUMBS = [
    "match_start",
    "checkpoint_reached",
    "achievement_unlocked",
    "ad_shown",
    "menu_open: settings",
    "menu_open: garage",
    "network_reconnect",
    "photo_mode_opened",
    "daily_reward_claimed",
]

WINDOW_START = datetime(2026, 11, 30, tzinfo=timezone.utc)
WINDOW_DAYS = 7


@dataclass(frozen=True)
class Profile:
    user_id: str
    platform: str
    device: str
    gpu: str
    ram_mb: int
    os_version: str
    app_version: str


def sample_profile(rng: random.Random) -> Profile:
    user_id = f"u_{rng.getrandbits(32):08x}"
    app_version = rng.choices(APP_VERSIONS, APP_VERSION_WEIGHTS)[0]
    if rng.random() < 0.45:
        device, gpu, ram = rng.choices(IOS_DEVICES, IOS_WEIGHTS)[0]
        os_version = rng.choices(IOS_VERSIONS, IOS_VERSION_WEIGHTS)[0]
        return Profile(user_id, "ios", device, gpu, ram, os_version, app_version)
    device, gpu, ram = rng.choices(ANDROID_DEVICES, ANDROID_WEIGHTS)[0]
    if gpu.startswith("Adreno"):
        gpu = f"{gpu} ({rng.choices(ADRENO_DRIVERS, ADRENO_DRIVER_WEIGHTS)[0]})"
    else:
        gpu = f"{gpu} ({rng.choice(MALI_DRIVERS)})"
    os_version = rng.choices(ANDROID_VERSIONS, ANDROID_VERSION_WEIGHTS)[0]
    return Profile(user_id, "android", device, gpu, ram, os_version, app_version)


# ---------------------------------------------------------------- frame helpers

def game_module(p: Profile) -> str:
    return "GameCore" if p.platform == "ios" else "libgamecore.so"


def gf(p: Profile, symbol: str, file: str, line: int) -> str:
    """A frame in our own code. Line numbers move a bit between app versions, like a real build."""
    return f"{game_module(p)}  {symbol}  ({file}:{line + LINE_SHIFT[p.app_version]})"


def sf(module: str, symbol: str) -> str:
    """A system or third party frame."""
    return f"{module}  {symbol}"


def main_tail(p: Profile) -> list[str]:
    frames = [gf(p, "Engine::RunFrame()", "engine.cpp", 412), gf(p, "Engine::Run()", "engine.cpp", 380)]
    if p.platform == "ios":
        frames += [sf("UIKitCore", "UIApplicationMain"), sf("dyld", "start")]
    else:
        frames += [gf(p, "android_main", "android_main.cpp", 57), sf("libc.so", "__start_thread")]
    return frames


def worker_tail(p: Profile, entry: str, file: str, line: int) -> list[str]:
    frames = [gf(p, entry, file, line), gf(p, "WorkerThread::Entry(void*)", "worker_thread.cpp", 31)]
    if p.platform == "ios":
        frames.append(sf("libsystem_pthread.dylib", "_pthread_start"))
    else:
        frames.append(sf("libc.so", "__pthread_start"))
    return frames


def segv(rng: random.Random, p: Profile, addr: int | None = None) -> tuple[str, str]:
    if addr is None:
        addr = rng.randrange(0x100000000, 0x2FFFFFFFF) & ~0xF
    if p.platform == "ios":
        return "EXC_BAD_ACCESS (KERN_INVALID_ADDRESS)", f"Attempted to dereference address 0x{addr:016x}"
    return "SIGSEGV (SEGV_MAPERR)", f"Fault address 0x{addr:016x}"


def sigabrt(p: Profile) -> str:
    return "EXC_CRASH (SIGABRT)" if p.platform == "ios" else "SIGABRT"


def abort_frames(p: Profile) -> list[str]:
    if p.platform == "ios":
        return [sf("libsystem_kernel.dylib", "__pthread_kill"), sf("libsystem_c.dylib", "abort")]
    return [sf("libc.so", "abort")]


def benign(rng: random.Random, lo: int = 1, hi: int = 4) -> list[str]:
    crumbs = [f"scene_load: {rng.choice(LEVELS)}"]
    crumbs += rng.sample(BENIGN_BREADCRUMBS, rng.randint(lo, hi))
    return crumbs


# ---------------------------------------------------------------- causes
# Each build function returns the parts of a report that depend on the bug.

Parts = dict


def build_texture_missing_asset(rng: random.Random, p: Profile) -> Parts:
    exc, msg = segv(rng, p, addr=0x18)
    return dict(
        thread="main",
        exception=exc,
        message=msg,
        frames=[
            gf(p, "TextureCache::Acquire(AssetId)", "texture_cache.cpp", 214),
            gf(p, "MaterialInstance::Bind(RenderContext&)", "material.cpp", 88),
            gf(p, "LevelStreamer::ActivateChunk(ChunkId)", "level_streamer.cpp", 301),
            gf(p, "LevelStreamer::Tick(float)", "level_streamer.cpp", 142),
            *main_tail(p),
        ],
        breadcrumbs=benign(rng) + ["scene_load: Canyon_03", f"chunk_activate: canyon_03_c{rng.randint(6, 8)}"],
    )


def build_texture_uaf_streaming(rng: random.Random, p: Profile) -> Parts:
    exc, msg = segv(rng, p)
    top = (
        gf(p, "TextureCache::Acquire(AssetId)", "texture_cache.cpp", 214)
        if rng.random() < 0.8
        else gf(p, "TextureCache::Release(TextureHandle)", "texture_cache.cpp", 251)
    )
    crumbs = benign(rng) + ["memory_warning", rng.choice(["texture_quality_reduced: high->medium", "texture_quality_reduced: medium->low"])]
    return dict(
        thread="streaming",
        exception=exc,
        message=msg,
        frames=[
            top,
            gf(p, "MipStreamer::UploadNextMip()", "mip_streamer.cpp", 77),
            *worker_tail(p, "StreamingThread::Run()", "streaming_thread.cpp", 45),
        ],
        breadcrumbs=crumbs,
    )


def build_adreno_driver_shader(rng: random.Random, p: Profile) -> Parts:
    driver_frame = sf("vulkan.adreno.so", f"<unknown> +0x{rng.randrange(0x1A0000, 0x1B0000):x}")
    if rng.random() < 0.5:
        caller = [gf(p, "ShaderLibrary::Warmup()", "shader_library.cpp", 64), gf(p, "Boot::LoadRenderer()", "boot.cpp", 120)]
        crumbs = ["app_launch"]
    else:
        caller = [gf(p, "MaterialInstance::Bind(RenderContext&)", "material.cpp", 88), gf(p, "Renderer::DrawScene()", "renderer.cpp", 233)]
        crumbs = benign(rng)
    return dict(
        thread="render",
        exception="SIGSEGV (SEGV_MAPERR)",
        message=f"Fault address 0x{rng.randrange(0x7000000000, 0x7FFFFFFFFF) & ~0xF:016x}",
        frames=[
            driver_frame,
            sf("vulkan.adreno.so", "vkCreateGraphicsPipelines"),
            gf(p, "VkPipelineCache::Compile(PipelineDesc const&)", "pipeline_cache.cpp", 190),
            *caller,
            *worker_tail(p, "RenderThread::Run()", "render_thread.cpp", 52),
        ],
        breadcrumbs=crumbs,
    )


OOM_STACKS = [
    [("ParticleSystem::Update(float)", "particles.cpp", 301), ("World::Update(float)", "world.cpp", 88)],
    [("PhysicsWorld::Step(float)", "physics_world.cpp", 156), ("World::Update(float)", "world.cpp", 91)],
    [("UIRenderer::DrawBatch(UIBatch const&)", "ui_renderer.cpp", 77), ("UIRenderer::Flush()", "ui_renderer.cpp", 140)],
    [("LevelStreamer::Tick(float)", "level_streamer.cpp", 142)],
    [("TextureCache::Acquire(AssetId)", "texture_cache.cpp", 214), ("MaterialInstance::Bind(RenderContext&)", "material.cpp", 88)],
    [("AudioBank::Load(BankId)", "audio_bank.cpp", 59), ("LevelStreamer::ActivateChunk(ChunkId)", "level_streamer.cpp", 301)],
]


def build_ios_oom_lowram(rng: random.Random, p: Profile) -> Parts:
    stack = rng.choice(OOM_STACKS)
    crumbs = benign(rng, 0, 2) + ["memory_warning"] * rng.randint(1, 3)
    if rng.random() < 0.6:
        crumbs.append("scene_load: Citadel_02")
    return dict(
        thread="main",
        exception="OOM_KILL",
        message="Process terminated by the OS under memory pressure",
        frames=[*(gf(p, s, f, ln) for s, f, ln in stack), *main_tail(p)],
        breadcrumbs=crumbs,
    )


def build_audio_resume_uaf(rng: random.Random, p: Profile) -> Parts:
    exc, msg = segv(rng, p)
    frames = []
    if rng.random() < 0.6:
        frames.append(gf(p, "VoiceBuffer::Read(float*, int)", "voice_buffer.cpp", 58))
    frames += [gf(p, "AudioMixer::MixVoices(int)", "audio_mixer.cpp", 233), gf(p, "AudioMixer::Render(float*, int)", "audio_mixer.cpp", 190)]
    if p.platform == "ios":
        frames += [sf("AudioToolbox", "AURemoteIO::PerformIO"), sf("libsystem_pthread.dylib", "_pthread_start")]
        extra = rng.choice([[], ["audio_interruption_began"], ["audio_route_changed: headphones"]])
    else:
        frames += [sf("liboboe.so", "oboe::AudioStreamAAudio::callbackLoop"), sf("libc.so", "__pthread_start")]
        extra = rng.choice([[], ["audio_focus_lost"]])
    return dict(
        thread="audio",
        exception=exc,
        message=msg,
        frames=frames,
        breadcrumbs=benign(rng) + extra + ["app_background", "app_foreground"],
    )


def build_save_cloud_mismatch(rng: random.Random, p: Profile) -> Parts:
    return dict(
        thread="main",
        exception=sigabrt(p),
        message="Assertion failed: chunk 'INV2' not recognised (save_serializer.cpp)",
        frames=[
            *abort_frames(p),
            gf(p, "Assert::Fail(char const*, char const*, int)", "assert.cpp", 22),
            gf(p, "SaveSerializer::ReadChunk(Reader&)", "save_serializer.cpp", 412),
            gf(p, "SaveGame::Load(SlotId)", "save_game.cpp", 97),
            gf(p, "MainMenu::OnContinue()", "main_menu.cpp", 140),
            *main_tail(p),
        ],
        breadcrumbs=["app_launch", "cloud_save_downloaded", "menu_open: main"],
    )


def build_controller_disconnect_race(rng: random.Random, p: Profile) -> Parts:
    exc, msg = segv(rng, p)
    pad = rng.choice(["DualSense", "Xbox Wireless", "Backbone One", "8BitDo Pro 2"])
    return dict(
        thread="input",
        exception=exc,
        message=msg,
        frames=[
            gf(p, "GamepadDevice::Poll()", "gamepad.cpp", 131),
            gf(p, "InputRouter::Dispatch()", "input_router.cpp", 66),
            *worker_tail(p, "InputThread::Run()", "input_thread.cpp", 28),
        ],
        breadcrumbs=[f"controller_connected: {pad}"] + benign(rng) + ["controller_disconnected"],
    )


def build_vulkan_swapchain_rotation(rng: random.Random, p: Profile) -> Parts:
    if rng.random() < 0.6:
        where = [
            gf(p, "VkRenderer::RecreateSwapchain()", "vk_renderer.cpp", 520),
            gf(p, "VkRenderer::OnSurfaceChanged(int, int)", "vk_renderer.cpp", 488),
        ]
    else:
        where = [
            gf(p, "VkRenderer::Present()", "vk_renderer.cpp", 611),
            gf(p, "Renderer::EndFrame()", "renderer.cpp", 301),
        ]
    return dict(
        thread="render",
        exception=sigabrt(p),
        message="Assertion failed: VkResult -1000001004 (VK_ERROR_OUT_OF_DATE_KHR) not handled",
        frames=[
            *abort_frames(p),
            gf(p, "Assert::Fail(char const*, char const*, int)", "assert.cpp", 22),
            *where,
            *worker_tail(p, "RenderThread::Run()", "render_thread.cpp", 52),
        ],
        breadcrumbs=benign(rng) + [rng.choice(["orientation_changed", "window_resized: split_screen", "orientation_changed"])],
    )


def build_iap_callback_after_scene_change(rng: random.Random, p: Profile) -> Parts:
    exc, msg = segv(rng, p, addr=0x0)
    tail = (
        [sf("libdispatch.dylib", "_dispatch_main_queue_callback_4CF"), *main_tail(p)[2:]]
        if p.platform == "ios"
        else [gf(p, "Java_com_game_billing_BillingBridge_onResult", "billing_jni.cpp", 44), *main_tail(p)[2:]]
    )
    item = rng.choice(["gem_pack_s", "gem_pack_m", "season_pass", "starter_bundle"])
    return dict(
        thread="main",
        exception=exc,
        message=msg,
        frames=[
            gf(p, "StoreScreen::OnPurchaseComplete(PurchaseResult const&)", "store_screen.cpp", 97),
            gf(p, "PurchaseManager::DispatchResult(PurchaseResult const&)", "purchase_manager.cpp", 210),
            *tail,
        ],
        breadcrumbs=benign(rng) + ["menu_open: store", f"iap_purchase_started: {item}", f"scene_load: {rng.choice(LEVELS)}"],
    )


def build_pathfinding_stack_overflow(rng: random.Random, p: Profile) -> Parts:
    depth = rng.randint(6, 10)
    exc = "EXC_BAD_ACCESS (Stack overflow)" if p.platform == "ios" else "SIGSEGV (SEGV_ACCERR)"
    return dict(
        thread="ai",
        exception=exc,
        message="Stack guard page hit",
        frames=[
            *[gf(p, "NavMesh::ExpandNode(NodeId, SearchState&)", "navmesh.cpp", 310)] * depth,
            gf(p, "NavMesh::FindPath(Vec3, Vec3)", "navmesh.cpp", 250),
            gf(p, "AIController::Think(float)", "ai_controller.cpp", 75),
            *worker_tail(p, "AIThread::Run()", "ai_thread.cpp", 40),
        ],
        breadcrumbs=benign(rng, 0, 2) + ["scene_load: Harbour_02", f"checkpoint_reached: harbour_02_cp{rng.randint(3, 5)}"],
    )


MISC_SYMBOLS = [
    ("JsonReader::ParseValue()", "json_reader.cpp"),
    ("Localization::Lookup(StringId)", "localization.cpp"),
    ("AchievementService::Sync()", "achievements.cpp"),
    ("AdBridge::OnClosed()", "ad_bridge.cpp"),
    ("ReplayRecorder::Flush()", "replay_recorder.cpp"),
    ("PhotoMode::Capture()", "photo_mode.cpp"),
    ("LeaderboardView::Refresh()", "leaderboard_view.cpp"),
    ("Telemetry::Enqueue(Event const&)", "telemetry.cpp"),
    ("FontAtlas::Glyph(uint32_t)", "font_atlas.cpp"),
    ("HapticsDriver::Play(Pattern)", "haptics.cpp"),
]


def build_misc(rng: random.Random, p: Profile) -> Parts:
    sym, file = rng.choice(MISC_SYMBOLS)
    exc, msg = segv(rng, p)
    return dict(
        thread="main",
        exception=exc,
        message=msg,
        frames=[gf(p, sym, file, rng.randint(20, 400)), *main_tail(p)],
        breadcrumbs=benign(rng),
    )


@dataclass(frozen=True)
class Cause:
    key: str
    description: str
    accepts: Callable[[Profile], bool]
    build: Callable[[random.Random, Profile], Parts]
    reports_per_user: tuple[int, int] = (1, 2)


CAUSES: list[Cause] = [
    Cause("texture_missing_asset", "Missing texture asset in Canyon_03 shipped in 2.4.0, null handle in TextureCache",
          lambda p: p.app_version == "2.4.0", build_texture_missing_asset, (1, 3)),
    Cause("texture_uaf_streaming", "Streaming thread uses a texture freed when quality drops under memory pressure",
          lambda p: True, build_texture_uaf_streaming),
    Cause("adreno_driver_shader", "Adreno driver V@0502 crashes compiling one pipeline",
          lambda p: "V@0502" in p.gpu, build_adreno_driver_shader, (1, 3)),
    Cause("ios_oom_lowram", "iOS devices with 3 GB RAM get killed for memory, mostly loading Citadel_02",
          lambda p: p.platform == "ios" and p.ram_mb <= 3072, build_ios_oom_lowram, (1, 3)),
    Cause("audio_resume_uaf", "Audio callback touches a voice freed while the app was in the background",
          lambda p: True, build_audio_resume_uaf),
    Cause("save_cloud_mismatch", "Cloud save written by 2.4.x has a chunk the loader rejects, crashes on every Continue",
          lambda p: p.app_version in ("2.4.0", "2.4.1"), build_save_cloud_mismatch, (3, 7)),
    Cause("controller_disconnect_race", "Input thread polls a gamepad object after it disconnects",
          lambda p: True, build_controller_disconnect_race),
    Cause("vulkan_swapchain_rotation", "Mali devices return VK_ERROR_OUT_OF_DATE_KHR on rotate, not handled",
          lambda p: p.platform == "android" and "Mali" in p.gpu, build_vulkan_swapchain_rotation),
    Cause("iap_callback_after_scene_change", "Purchase result arrives after the store screen was destroyed",
          lambda p: True, build_iap_callback_after_scene_change),
    Cause("pathfinding_stack_overflow", "Recursive path search blows the stack on one Harbour_02 navmesh",
          lambda p: True, build_pathfinding_stack_overflow),
]
CAUSE_BY_KEY = {c.key: c for c in CAUSES}
MISC = Cause("misc", "One-off crash with no shared cause", lambda p: True, build_misc, (1, 1))


def sample_profile_for(rng: random.Random, cause: Cause) -> Profile:
    for _ in range(10_000):
        p = sample_profile(rng)
        if cause.accepts(p):
            return p
    raise RuntimeError(f"couldn't sample a profile for {cause.key}")


# ---------------------------------------------------------------- batches

DECOY_CRUMBS = [
    (0.30, ["memory_warning"]),
    (0.20, ["app_background", "app_foreground"]),
    (0.12, ["orientation_changed"]),
    (0.10, ["controller_connected: Xbox Wireless", "controller_disconnected"]),
    (0.10, ["menu_open: store", "iap_purchase_started: gem_pack_s"]),
]


def harden(rng: random.Random, parts: Parts) -> Parts:
    """Hard mode: same bugs, fewer giveaways. Nothing is removed that a person couldn't
    still work out from the frames and breadcrumbs."""
    parts = dict(parts)
    # worker threads often aren't named in real reports
    if parts["thread"] != "main":
        parts["thread"] = f"Thread-{rng.randint(2, 40)}"
    # assert messages without the detail, so the frames have to do the work
    if parts["message"].startswith("Assertion failed"):
        parts["message"] = "Assertion failed"
    # breadcrumbs that look like clues but turn up everywhere. Never at the end,
    # so the last thing before the crash is still the real one
    crumbs = list(parts["breadcrumbs"])
    for p, events in DECOY_CRUMBS:
        if rng.random() < p and len(crumbs) > 1:
            at = rng.randint(0, len(crumbs) - 2)
            crumbs[at:at] = events
    parts["breadcrumbs"] = crumbs
    return parts


def make_batch(
    seed: int,
    n_reports: int = 500,
    cause_keys: list[str] | None = None,
    misc_share: float | None = None,
    hard: bool = False,
) -> tuple[list[CrashReport], dict[str, str]]:
    """Returns (reports, labels). labels maps report_id to cause key, or misc:<function> for one-offs."""
    rng = random.Random(seed)
    if misc_share is None:
        misc_share = 0.06 if hard else 0.03

    if cause_keys is None:
        k = rng.randint(6, len(CAUSES))
        causes = rng.sample(CAUSES, k)
    else:
        causes = [CAUSE_BY_KEY[key] for key in cause_keys]

    # long tail of sizes, like a real crash dashboard
    weights = [1 / (i + 1) ** 0.9 for i in range(len(causes))]
    rng.shuffle(weights)
    total_w = sum(weights)
    n_misc = round(n_reports * misc_share)
    n_main = n_reports - n_misc
    targets = [max(5, round(n_main * w / total_w)) for w in weights]

    drafts: list[tuple[str, Profile, Parts]] = []
    for cause, target in zip(causes, targets):
        made = 0
        while made < target:
            p = sample_profile_for(rng, cause)
            for _ in range(min(rng.randint(*cause.reports_per_user), target - made)):
                drafts.append((cause.key, p, cause.build(rng, p)))
                made += 1
    for _ in range(n_misc):
        p = sample_profile(rng)
        drafts.append(("misc", p, MISC.build(rng, p)))

    if hard:
        drafts = [(key, p, harden(rng, parts)) for key, p, parts in drafts]

    # random times across the week, then ids in time order so ids say nothing about the cause
    timed = [(WINDOW_START + timedelta(seconds=rng.randrange(WINDOW_DAYS * 86400)), d) for d in drafts]
    timed.sort(key=lambda t: t[0])

    reports: list[CrashReport] = []
    labels: dict[str, str] = {}
    for i, (ts, (key, p, parts)) in enumerate(timed, start=1):
        rid = f"CR-{i:05d}"
        reports.append(CrashReport(
            report_id=rid,
            user_id=p.user_id,
            timestamp=ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
            app_version=p.app_version,
            platform=p.platform,
            os_version=p.os_version,
            device=p.device,
            gpu=p.gpu,
            ram_mb=p.ram_mb,
            **parts,
        ))
        # two one-offs in the same function are fairly the same bug, so label misc by top frame
        labels[rid] = f"misc:{parts['frames'][0].split('  ')[1]}" if key == "misc" else key
    return reports, labels
