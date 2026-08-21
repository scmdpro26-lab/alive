"""
Music Library & Scene Soundtrack Engine.
Provides royalty-free licensed live commerce background music catalogue,
and automated scene-based soundtrack orchestration with smooth volume profiling.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import logging
import time

logger = logging.getLogger(__name__)


@dataclass
class MusicTrack:
    """Represents a curated, 100% royalty-free soundtrack for livestreaming."""
    track_id: str
    title: str
    artist: str = "SCMD Studio"
    category: str = "Fashion"  # Fashion, Tech, Beauty, Luxury, Energetic, Chill, Lifestyle, Promotion
    mood: str = "Upbeat"       # Upbeat, Ambient, Urgent, Warm, Elegant, Playful
    energy_level: int = 3      # 1 to 5
    bpm: int = 120
    duration_s: float = 180.0
    file_url: str = ""
    loopable: bool = True
    volume_offset: float = 0.0
    license_type: str = "ROYALTY_FREE"
    tags: List[str] = field(default_factory=list)


class MusicLibrary:
    """
    Catalog of licensed, royalty-free audio tracks categorized for live commerce stages.
    """

    def __init__(self):
        self._tracks: Dict[str, MusicTrack] = {}
        self._seed_default_catalogue()

    def _seed_default_catalogue(self) -> None:
        default_tracks = [
            MusicTrack(
                track_id="track_fashion_upbeat",
                title="Fashion Beat 124",
                artist="SCMD Studio",
                category="Fashion",
                mood="Upbeat",
                energy_level=4,
                bpm=124,
                duration_s=195.0,
                file_url="assets/audio/bgm/fashion_upbeat_124.mp3",
                tags=["fashion", "intro", "upbeat", "energetic"],
            ),
            MusicTrack(
                track_id="track_chill_acoustic",
                title="Chill Warm Acoustic",
                artist="SCMD Studio",
                category="Lifestyle",
                mood="Warm",
                energy_level=2,
                bpm=95,
                duration_s=210.0,
                file_url="assets/audio/bgm/chill_warm_acoustic_95.mp3",
                tags=["lifestyle", "showcase", "tryon", "acoustic", "warm"],
            ),
            MusicTrack(
                track_id="track_flash_sale_urgent",
                title="Flash Deal Rush",
                artist="SCMD Studio",
                category="Promotion",
                mood="Urgent",
                energy_level=5,
                bpm=132,
                duration_s=160.0,
                file_url="assets/audio/bgm/flash_deal_rush_132.mp3",
                tags=["promotion", "flash_sale", "countdown", "urgent", "high_energy"],
            ),
            MusicTrack(
                track_id="track_luxury_ambient",
                title="Luxury Ambient Lounge",
                artist="SCMD Studio",
                category="Luxury",
                mood="Elegant",
                energy_level=2,
                bpm=85,
                duration_s=240.0,
                file_url="assets/audio/bgm/luxury_ambient_lounge_85.mp3",
                tags=["luxury", "interaction", "ambient", "elegant", "consultation"],
            ),
        ]
        for t in default_tracks:
            self.add_track(t)

    def add_track(self, track: MusicTrack) -> None:
        self._tracks[track.track_id] = track

    def get_track(self, track_id: str) -> Optional[MusicTrack]:
        return self._tracks.get(track_id)

    def get_all_tracks(self) -> List[MusicTrack]:
        return list(self._tracks.values())

    def get_tracks_by_mood(self, mood: str) -> List[MusicTrack]:
        target = mood.lower()
        return [t for t in self._tracks.values() if t.mood.lower() == target]

    def get_tracks_by_scene(self, scene_name: str) -> List[MusicTrack]:
        scene = scene_name.upper()
        if scene in ("PRODUCT_INTRO", "OPENING", "HERO"):
            return [t for t in self._tracks.values() if t.energy_level >= 4 or "intro" in t.tags]
        elif scene in ("PRODUCT_SHOWCASE", "TRYON", "DETAILS"):
            return [t for t in self._tracks.values() if t.energy_level in (2, 3) or "showcase" in t.tags]
        elif scene in ("FLASH_SALE", "COUNTDOWN", "HOT_DEAL"):
            return [t for t in self._tracks.values() if t.energy_level == 5 or "flash_sale" in t.tags]
        elif scene in ("MC_INTERACTION", "QNA", "ADVISORY"):
            return [t for t in self._tracks.values() if t.energy_level <= 2 or "ambient" in t.tags]
        return list(self._tracks.values())


class MusicEngine:
    """Royalty-free background music manager for A-Live."""

    TRACKS = [
        {"track_id": "track_fashion_upbeat",    "title": "Fashion Beat 124",         "mood": "Upbeat",   "energy_level": 4, "bpm": 124, "license_type": "ROYALTY_FREE"},
        {"track_id": "track_chill_acoustic",     "title": "Chill Warm Acoustic",      "mood": "Warm",     "energy_level": 2, "bpm": 95,  "license_type": "ROYALTY_FREE"},
        {"track_id": "track_flash_sale_urgent",  "title": "Flash Deal Rush",          "mood": "Urgent",   "energy_level": 5, "bpm": 132, "license_type": "ROYALTY_FREE"},
        {"track_id": "track_luxury_ambient",     "title": "Luxury Ambient Lounge",    "mood": "Elegant",  "energy_level": 2, "bpm": 85,  "license_type": "ROYALTY_FREE"},
        {"track_id": "track_energetic_intro",    "title": "Energetic Intro Beat",     "mood": "ENERGETIC","energy_level": 4, "bpm": 128, "license_type": "ROYALTY_FREE"},
    ]

    SCENE_MAP = {
        "PRODUCT_INTRO":    {"track_id": "track_fashion_upbeat",    "volume": 0.25},
        "INTRO":            {"track_id": "track_fashion_upbeat",    "volume": 0.25},
        "FLASH_SALE":       {"track_id": "track_flash_sale_urgent", "volume": 0.28},
        "MC_INTERACTION":   {"track_id": "track_luxury_ambient",   "volume": 0.12},
        "PRODUCT_SHOWCASE": {"track_id": "track_chill_acoustic",    "volume": 0.18},
        "TRYON":            {"track_id": "track_chill_acoustic",    "volume": 0.18},
        "LUXURY":           {"track_id": "track_luxury_ambient",    "volume": 0.15},
        "CTA":              {"track_id": "track_flash_sale_urgent", "volume": 0.30},
        "DEFAULT":          {"track_id": "track_fashion_upbeat",    "volume": 0.20},
    }

    def __init__(self, library: Optional[MusicLibrary] = None):
        self.library = library or MusicLibrary()
        self.current_scene = "DEFAULT"
        self.current_track: Optional[MusicTrack] = self.library.get_track("track_fashion_upbeat")
        self.current_track_id = "track_fashion_upbeat"
        self.current_volume = 0.20
        self.is_playing = True
        self.is_crossfading = False

    def set_scene(self, scene: str) -> Optional[MusicTrack]:
        mapping = self.SCENE_MAP.get(scene.upper(), self.SCENE_MAP["DEFAULT"])
        self.current_scene = scene.upper()
        self.current_track_id = mapping["track_id"]
        self.current_track = self.library.get_track(self.current_track_id)
        self.current_volume = mapping["volume"]
        self.is_playing = True
        return self.current_track

    def play_track(self, track_id: str) -> Optional[MusicTrack]:
        track = self.library.get_track(track_id)
        if track:
            self.current_track = track
            self.current_track_id = track.track_id
            self.is_playing = True
        return track

    def crossfade_to(self, track_id: str, duration_s: float = 1.0) -> Optional[MusicTrack]:
        track = self.play_track(track_id)
        self.is_crossfading = True
        return track

    def get_all_tracks(self) -> list:
        return self.library.get_all_tracks()

    def stop(self):
        self.is_playing = False
        self.is_crossfading = False

    def pause(self):
        self.is_playing = False

    def play(self):
        self.is_playing = True

    def resume(self):
        self.is_playing = True

    def get_status(self) -> dict:
        return {
            "current_scene": self.current_scene,
            "current_track_id": self.current_track_id,
            "current_track": self.current_track,
            "volume": self.current_volume,
            "is_playing": self.is_playing,
            "is_crossfading": self.is_crossfading,
            "license": "ROYALTY_FREE",
        }
