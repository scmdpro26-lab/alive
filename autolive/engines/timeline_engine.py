"""
Timeline Engine: Manages scheduled background script presentation.
Never bypasses LiveDirector (Invariant 7, 30).
"""

from dataclasses import dataclass
from typing import List, Optional, Callable
import asyncio
import logging

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.gateway import ExecutionGateway

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TimelineSegment:
    segment_id: str
    title: str
    script_text: str
    duration_s: float = 3.0
    mc_action: Optional[str] = "PRESENT_PRODUCT"
    video_clip_id: Optional[str] = None
    video_url: Optional[str] = None
    broll_layout: str = "PIP_CORNER"  # PIP_CORNER, FULL_SCREEN, SPLIT_VERTICAL, NONE


class TimelineEngine:
    """
    Drives continuous background livestream sales script.
    Submits all actions with Priority 4 (TTS_TIMELINE) through ExecutionGateway/Director.
    """

    def __init__(self, gateway: ExecutionGateway):
        self.gateway: ExecutionGateway = gateway
        self._segments: List[TimelineSegment] = []
        self._current_index: int = 0
        self._is_running: bool = False
        self._loop_task: Optional[asyncio.Task] = None

    def get_current_segment(self) -> Optional[TimelineSegment]:
        if self._segments and 0 <= self._current_index < len(self._segments):
            return self._segments[self._current_index]
        return None

    def get_all_segments(self) -> List[TimelineSegment]:
        return list(self._segments)

    def set_segments(self, segments: List[TimelineSegment]) -> None:
        self._segments = list(segments)
        self._current_index = 0

    def start(self) -> None:
        if not self._segments:
            logger.warning("TimelineEngine: No segments configured to play.")
            return
        self._is_running = True
        self._loop_task = asyncio.create_task(self._run_timeline_loop())
        logger.info("TimelineEngine started.")

    def stop(self) -> None:
        self._is_running = False
        if self._loop_task and not self._loop_task.done():
            self._loop_task.cancel()
        logger.info("TimelineEngine stopped.")

    async def _run_timeline_loop(self) -> None:
        """Continuously cycles through timeline script segments."""
        while self._is_running and self._segments:
            segment = self._segments[self._current_index]

            # Calculate dynamic duration based on natural Vietnamese speech rate (~13 chars/sec + natural breathing pause)
            text_len = len(segment.script_text.strip())
            spoken_duration_s = max(segment.duration_s, (text_len / 13.0) + 1.8)

            action = ActionRequest.create(
                action_type="TTS_TIMELINE",
                domain=ActionDomain.AUDIO,
                priority=AudioPriority.TTS_TIMELINE,
                payload={
                    "text": segment.script_text,
                    "duration_s": spoken_duration_s,
                    "segment_id": segment.segment_id,
                },
                ttl_seconds=60.0,
            )

            logger.debug(f"TimelineEngine submitting segment: {segment.title} (Duration: {spoken_duration_s:.1f}s)")
            await self.gateway.submit_and_execute(action)

            # Wait for full sentence playback + natural breath buffer before next segment
            try:
                await asyncio.sleep(spoken_duration_s + 0.8)
            except asyncio.CancelledError:
                break

            self._current_index = (self._current_index + 1) % len(self._segments)
