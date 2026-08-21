"""
Video B-Roll & Script Stitcher Manager.
Manages product video clips, trimming, B-roll overlays, and script video timelines.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Any
import os
import logging

logger = logging.getLogger(__name__)


class BRollLayout(str, Enum):
    PIP_CORNER = "PIP_CORNER"       # Picture-in-picture in top-right or corner
    FULL_SCREEN = "FULL_SCREEN"     # Full screen product closeup
    SPLIT_VERTICAL = "SPLIT_VERTICAL" # 50% MC / 50% Product video
    NONE = "NONE"                   # Virtual MC only


@dataclass
class VideoWindow:
    """Represents a virtual sub-window slice of a video clip."""
    window_id: str
    name: str
    start_s: float
    end_s: float
    has_speech: bool = False
    loopable: bool = False

    @property
    def duration_s(self) -> float:
        return max(0.1, self.end_s - self.start_s)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "window_id": self.window_id,
            "name": self.name,
            "start_s": self.start_s,
            "end_s": self.end_s,
            "duration_s": self.duration_s,
            "has_speech": self.has_speech,
            "loopable": self.loopable,
        }


@dataclass
class VideoClip:
    """Represents a product video clip / B-roll asset."""
    clip_id: str
    name: str
    file_path: str
    duration_s: float
    start_offset_s: float = 0.0
    end_offset_s: Optional[float] = None
    broll_layout: BRollLayout = BRollLayout.PIP_CORNER
    product_id: Optional[str] = None
    description: str = ""
    has_speech: bool = False
    audio_level: float = 0.85
    is_primary_narration: bool = False
    windows: List[VideoWindow] = field(default_factory=list)

    @property
    def effective_duration(self) -> float:
        end = self.end_offset_s if self.end_offset_s is not None else self.duration_s
        return max(0.1, end - self.start_offset_s)

    @property
    def video_url(self) -> str:
        return self.file_path

    def get_window_by_cycle(self, cycle_index: int) -> VideoWindow:
        if not self.windows:
            return VideoWindow(
                window_id="default_full",
                name=self.name,
                start_s=self.start_offset_s,
                end_s=self.end_offset_s if self.end_offset_s is not None else self.duration_s,
                has_speech=self.has_speech,
            )
        idx = cycle_index % len(self.windows)
        return self.windows[idx]


class VideoManager:
    """
    Manages library of B-Roll video clips, trims video segments,
    and coordinates playback synchronization with TimelineEngine.
    """

    def __init__(self, video_dir: str = "assets/videos"):
        self.video_dir = video_dir
        self._clips: Dict[str, VideoClip] = {}
        self._seed_sample_clips()

    def _seed_sample_clips(self):
        """Seed default sample product video clips."""
        sample_1 = VideoClip(
            clip_id="clip_polo_closeup",
            name="Cận Cảnh Chất Vải Cá Sấu",
            file_path="/assets/videos/video1.mp4",
            duration_s=8.0,
            start_offset_s=0.0,
            end_offset_s=6.0,
            broll_layout=BRollLayout.FULL_SCREEN,
            product_id="SKU_POLO_01",
            description="Video quay cận cảnh chất vải co giãn và đường may tinh tế",
            has_speech=True,
            audio_level=0.85,
            is_primary_narration=True,
            windows=[
                VideoWindow(window_id="hook_3s", name="Hook chớp nhoáng 3s", start_s=0.0, end_s=3.0, has_speech=True),
                VideoWindow(window_id="feature_5s", name="Feature 5s", start_s=2.5, end_s=7.5, has_speech=False),
                VideoWindow(window_id="full_10s", name="Full 10s", start_s=0.0, end_s=10.0, has_speech=False),
            ],
        )
        sample_2 = VideoClip(
            clip_id="clip_polo_tryon",
            name="Người Mẫu Mặc Thử Form Áo",
            file_path="/assets/videos/1.mp4",
            duration_s=10.0,
            start_offset_s=0.0,
            end_offset_s=8.0,
            broll_layout=BRollLayout.FULL_SCREEN,
            product_id="SKU_POLO_01",
            description="Người mẫu 1m75 mặc size L đi lại tôn dáng",
            has_speech=True,
            audio_level=0.85,
            is_primary_narration=True,
        )
        sample_3 = VideoClip(
            clip_id="clip_jean_elastic",
            name="Test Co Giãn Quần Jean",
            file_path="/assets/videos/2.mp4",
            duration_s=7.0,
            start_offset_s=0.0,
            end_offset_s=5.0,
            broll_layout=BRollLayout.FULL_SCREEN,
            product_id="SKU_JEAN_02",
            description="Kéo dãn 4 chiều đàn hồi cực tốt",
            has_speech=False,
            audio_level=0.40,
            is_primary_narration=False,
        )

        self._clips[sample_1.clip_id] = sample_1
        self._clips[sample_2.clip_id] = sample_2
        self._clips[sample_3.clip_id] = sample_3

    def get_all_clips(self) -> List[VideoClip]:
        return list(self._clips.values())

    def get_clip(self, clip_id: str) -> Optional[VideoClip]:
        return self._clips.get(clip_id)

    def add_clip(self, clip: VideoClip) -> None:
        self._clips[clip.clip_id] = clip
        logger.info(f"VideoManager added clip: {clip.name} ({clip.clip_id})")

    def trim_clip(self, clip_id: str, start_s: float, end_s: float) -> Optional[VideoClip]:
        """Trim start and end points of a clip."""
        clip = self._clips.get(clip_id)
        if not clip:
            return None

        updated_clip = VideoClip(
            clip_id=clip.clip_id,
            name=clip.name,
            file_path=clip.file_path,
            duration_s=clip.duration_s,
            start_offset_s=max(0.0, start_s),
            end_offset_s=min(clip.duration_s, end_s) if end_s > 0 else clip.duration_s,
            broll_layout=clip.broll_layout,
            product_id=clip.product_id,
            description=clip.description,
            has_speech=clip.has_speech,
            audio_level=clip.audio_level,
            is_primary_narration=clip.is_primary_narration,
            windows=clip.windows,
        )
        self._clips[clip_id] = updated_clip
        logger.info(f"VideoManager trimmed clip {clip_id}: {start_s}s -> {end_s}s (Duration: {updated_clip.effective_duration}s)")
        return updated_clip
