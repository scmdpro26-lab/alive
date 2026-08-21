"""
Timeline Engine: Manages scheduled background script presentation.
Never bypasses LiveDirector (Invariant 7, 30).

Improvements (v4.1):
  - [2] FlashSaleTimerConfig: auto FOMO announcements every N minutes
  - [3] script_variants: random script rotation to defeat TikTok duplicate detection
  - [4] obs_scene_callback: automatic OBS scene switching on segment change
"""

import random
from dataclasses import dataclass, field
from typing import List, Optional, Callable, Awaitable, Any
import asyncio
import logging

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.gateway import ExecutionGateway

logger = logging.getLogger(__name__)

# ─── Default FOMO scripts for Flash Sale Timer ─────────────────────────────
_DEFAULT_FOMO_SCRIPTS: List[str] = [
    "Cảnh báo flash sale! Shop đang áp dụng mức giá ưu đãi đặc biệt ngay trong phiên live này nha các bác ơi! Ai chưa bấm giỏ hàng thì nhanh tay lên nhé!",
    "Thông báo khẩn từ shop! Deal hời đang mở ngay bây giờ, số lượng ưu đãi có hạn, các bác nhanh tay bấm vào giỏ hàng góc trái màn hình nhé!",
    "Đây là deal hot nhất hôm nay! Shop áp dụng giá ưu đãi đặc biệt, ai muốn mua thì nhanh chốt ngay kẻo hết mã giảm giá nhé!",
    "Ưu đãi flash sale đang diễn ra trực tiếp! Các bác bấm ngay vào giỏ hàng góc trái nhé, số lượng suất giảm giá có hạn ạ!",
    "Shop vừa mở flash sale trợ giá đặc biệt! Giảm giá sâu duy nhất trong phiên live này thôi ạ! Bấm giỏ hàng ngay để không bỏ lỡ nha!",
]


@dataclass(frozen=True)
class TimelineSegment:
    """
    A single script segment in the live timeline.

    Fields:
      script_text     — primary script (always present, used as fallback)
      script_variants — optional pool of variant scripts; one is chosen randomly
                        each loop iteration to defeat TikTok duplicate detection.
                        Empty tuple → always use script_text (backward compatible).
      obs_scene_name  — optional OBS scene name to switch to when this segment
                        starts. None → no OBS scene change (backward compatible).
    """
    segment_id: str
    title: str
    script_text: str
    duration_s: float = 3.0
    mc_action: Optional[str] = "PRESENT_PRODUCT"
    video_clip_id: Optional[str] = None
    video_url: Optional[str] = None
    broll_layout: str = "PIP_CORNER"
    # [CẢI TIẾN 3] Script variant pool for anti-repeat scrambling
    script_variants: tuple = ()
    # [CẢI TIẾN 4] OBS scene to switch to when this segment starts
    obs_scene_name: Optional[str] = None
    has_video_speech: bool = True
    pause_after_segment_s: float = 1.5
    video_window: Optional[Any] = None


@dataclass
class FlashSaleTimerConfig:
    """
    [CẢI TIẾN 2] Configuration for the automatic FOMO flash-sale announcement timer.

    interval_s    — seconds between announcements (default: 360 = 6 minutes)
    fomo_scripts  — pool of FOMO scripts to rotate through; shuffled on each fire
    enabled       — master on/off toggle
    """
    interval_s: float = 360.0
    fomo_scripts: List[str] = field(default_factory=lambda: list(_DEFAULT_FOMO_SCRIPTS))
    enabled: bool = False


class TimelineEngine:
    """
    Drives continuous background livestream sales script.
    Submits all actions with Priority 4 (TTS_TIMELINE) through ExecutionGateway/Director.

    v4.1 additions (all backward-compatible):
      - Flash sale timer coroutine (configurable, off by default)
      - Script variant scrambler (opt-in per segment)
      - OBS scene auto-switch via injected callback (optional)
    """

    def __init__(
        self,
        gateway: ExecutionGateway,
        obs_scene_callback: Optional[Callable[[str], Awaitable[None]]] = None,
        audio_director: Optional[Any] = None,
        music_engine: Optional[Any] = None,
        video_manager: Optional[Any] = None,
    ):
        self.gateway: ExecutionGateway = gateway
        self.obs_scene_callback: Optional[Callable[[str], Awaitable[None]]] = obs_scene_callback
        self.audio_director = audio_director
        self.music_engine = music_engine
        self.video_manager = video_manager
        self._segments: List[TimelineSegment] = []
        self._current_index: int = 0
        self._is_running: bool = False
        self._loop_task: Optional[asyncio.Task] = None
        self._cycle_count: int = 0

        # [CẢI TIẾN 2] Flash sale timer state
        self._flash_timer_config: Optional[FlashSaleTimerConfig] = None
        self._flash_timer_task: Optional[asyncio.Task] = None
        self._fomo_script_index: int = 0

    # ─── Public API ──────────────────────────────────────────────────────────

    def get_current_segment(self) -> Optional[TimelineSegment]:
        if self._segments and 0 <= self._current_index < len(self._segments):
            return self._segments[self._current_index]
        return None

    def get_all_segments(self) -> List[TimelineSegment]:
        return list(self._segments)

    def set_segments(self, segments: List[TimelineSegment]) -> None:
        self._segments = list(segments)
        self._current_index = 0
        try:
            loop = asyncio.get_running_loop()
            if loop.is_running() and not self._is_running and len(self._segments) > 0:
                self.start()
        except RuntimeError:
            pass

    def configure_flash_sale_timer(self, config: FlashSaleTimerConfig) -> None:
        self._flash_timer_config = config
        if config.enabled and self._is_running and self._flash_timer_task is None:
            try:
                loop = asyncio.get_running_loop()
                self._flash_timer_task = loop.create_task(self._run_flash_sale_loop())
            except RuntimeError:
                pass
        elif not config.enabled and self._flash_timer_task:
            self._flash_timer_task.cancel()
            self._flash_timer_task = None

    def start(self) -> None:
        if self._is_running:
            return
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            logger.debug("TimelineEngine: No active event loop, deferring loop start.")
            return

        self._is_running = True
        self._loop_task = loop.create_task(self._run_timeline_loop())

        if self._flash_timer_config and self._flash_timer_config.enabled:
            self._flash_timer_task = loop.create_task(self._run_flash_sale_loop())
        logger.info("TimelineEngine started.")

    def stop(self) -> None:
        self._is_running = False
        if self._loop_task and not self._loop_task.done():
            self._loop_task.cancel()
        self._loop_task = None
        if self._flash_timer_task and not self._flash_timer_task.done():
            self._flash_timer_task.cancel()
        self._flash_timer_task = None
        logger.info("TimelineEngine stopped.")

    # ─── [CẢI TIẾN 3] Script variant picker ─────────────────────────────────

    @staticmethod
    def _pick_script(segment: TimelineSegment) -> str:
        """
        Pick a script to speak for this segment.
        If script_variants is non-empty, choose randomly from the pool.
        Falls back to script_text (backward compatible).
        """
        if segment.script_variants:
            chosen = random.choice(segment.script_variants)
            return chosen
        return segment.script_text

    # ─── [CẢI TIẾN 4] OBS scene switch helper ────────────────────────────────

    async def _try_switch_obs_scene(self, scene_name: str) -> None:
        """Call the injected OBS scene callback safely (errors must not crash the loop)."""
        if not self.obs_scene_callback or not scene_name:
            return
        try:
            await self.obs_scene_callback(scene_name)
        except Exception as e:
            # OBS may not be connected — degrade gracefully, never crash
            logger.warning(f"[TimelineEngine] OBS scene switch failed (degraded): {e}")

    # ─── Core timeline loop ───────────────────────────────────────────────────

    async def _run_timeline_loop(self) -> None:
        """Continuously cycles through timeline script segments."""
        while self._is_running and self._segments:
            segment = self._segments[self._current_index]

            # 1. OBS Scene & Music Scene synchronization
            if segment.obs_scene_name:
                await self._try_switch_obs_scene(segment.obs_scene_name)
                if self.music_engine and hasattr(self.music_engine, "set_scene"):
                    self.music_engine.set_scene(segment.obs_scene_name)

            # 2. Virtual Video Window & Duration resolution
            effective_duration = segment.duration_s
            has_speech = getattr(segment, "has_video_speech", True)
            if getattr(segment, "video_window", None):
                win = segment.video_window
                effective_duration = win.duration_s
                has_speech = win.has_speech
            elif self.video_manager and segment.video_clip_id:
                clip = self.video_manager.get_clip(segment.video_clip_id)
                if clip:
                    win = clip.get_window_by_cycle(self._cycle_count)
                    effective_duration = win.duration_s
                    has_speech = win.has_speech or clip.has_speech
            elif not segment.video_clip_id:
                has_speech = False

            # 3. Audio Director Video Focus Acquisition
            req_id = f"video_focus_{segment.segment_id}"
            if self.audio_director and hasattr(self.audio_director, "request_focus"):
                from autolive.domain.actions.action_types import AudioBusType
                self.audio_director.request_focus(
                    request_id=req_id,
                    bus=AudioBusType.VIDEO,
                    priority=AudioPriority.VIDEO_SPEECH if has_speech else AudioPriority.VIDEO_BROLL,
                    source=segment.segment_id,
                    duration_s=effective_duration,
                )

            # 4. Speech Narration execution (Single-Narration: only submit TTS if video has no speech)
            if not has_speech and segment.script_text:
                script_to_speak = self._pick_script(segment)
                action = ActionRequest.create(
                    action_type="TTS_TIMELINE",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.TTS_TIMELINE,
                    payload={
                        "text": script_to_speak,
                        "duration_s": effective_duration,
                        "segment_id": segment.segment_id,
                    },
                    ttl_seconds=60.0,
                )
                await self.gateway.submit_and_execute(action)

            # 5. Playback wait & Breathing pause interval
            pause_s = min(getattr(segment, "pause_after_segment_s", 1.5), 0.01) if effective_duration <= 0.05 else getattr(segment, "pause_after_segment_s", 1.5)
            try:
                await asyncio.sleep(effective_duration + pause_s)
            except asyncio.CancelledError:
                if self.audio_director and hasattr(self.audio_director, "release_focus"):
                    from autolive.domain.actions.action_types import AudioBusType
                    self.audio_director.release_focus(req_id, AudioBusType.VIDEO)
                break

            # 6. Release video audio focus after segment + pause
            if self.audio_director and hasattr(self.audio_director, "release_focus"):
                from autolive.domain.actions.action_types import AudioBusType
                self.audio_director.release_focus(req_id, AudioBusType.VIDEO)

            self._cycle_count += 1
            self._current_index = (self._current_index + 1) % len(self._segments)

    # ─── [CẢI TIẾN 2] Flash sale timer loop ──────────────────────────────────

    async def _run_flash_sale_loop(self) -> None:
        """
        Fires a FOMO announcement at a configurable interval.
        Submits at Priority 4 (TTS_TIMELINE) — Director arbitrates with timeline;
        never bypasses Director (Invariant 7).
        """
        cfg = self._flash_timer_config
        if not cfg or not cfg.fomo_scripts:
            return

        # Shuffle scripts once at start so rotation is unpredictable
        scripts = list(cfg.fomo_scripts)
        random.shuffle(scripts)
        idx = 0

        while self._is_running:
            try:
                await asyncio.sleep(cfg.interval_s)
            except asyncio.CancelledError:
                break

            if not self._is_running:
                break

            fomo_text = scripts[idx % len(scripts)]
            idx += 1

            action = ActionRequest.create(
                action_type="TTS_TIMELINE",
                domain=ActionDomain.AUDIO,
                priority=AudioPriority.TTS_TIMELINE,
                payload={
                    "text": fomo_text,
                    "duration_s": max(4.0, len(fomo_text) / 13.0 + 1.5),
                    "segment_id": "flash_sale_fomo_timer",
                },
                ttl_seconds=30.0,
            )
            logger.info(
                f"[TimelineEngine] Flash sale timer fired: '{fomo_text[:50]}...'"
            )
            await self.gateway.submit_and_execute(action)
