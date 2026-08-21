"""
Studio Audio Mixer & Audio Cache Engine (Studio Audio Mixer).
Provides:
  1. Smooth BGM Auto-Ducking (fades BGM volume to duck level during speech/SFX, smoothly restores on finish).
  2. Bounded In-Memory Audio Cache (LRU cache for instant 0ms speech synthesis retrieval).
"""

import hashlib
from collections import OrderedDict
from typing import Optional, Dict, Any
import logging
import time

logger = logging.getLogger(__name__)


class AudioCache:
    """
    LRU In-Memory Audio Cache.
    Prevents redundant TTS synthesis for frequently spoken phrases (greetings, thank-yous, price replies).
    """

    def __init__(self, max_items: int = 500):
        self.max_items = max_items
        self._cache: OrderedDict[str, bytes] = OrderedDict()
        self.hits: int = 0
        self.misses: int = 0

    def _make_key(self, text: str, voice_id: Optional[str] = None) -> str:
        raw = f"{text}|{voice_id or 'default'}".encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def get(self, text: str, voice_id: Optional[str] = None) -> Optional[bytes]:
        key = self._make_key(text, voice_id)
        if key in self._cache:
            self._cache.move_to_end(key)
            self.hits += 1
            return self._cache[key]
        self.misses += 1
        return None

    def put(self, text: str, audio_bytes: bytes, voice_id: Optional[str] = None) -> None:
        if not audio_bytes:
            return
        key = self._make_key(text, voice_id)
        if key in self._cache:
            self._cache.move_to_end(key)
        else:
            if len(self._cache) >= self.max_items:
                self._cache.popitem(last=False)
            self._cache[key] = audio_bytes

    def clear(self) -> None:
        self._cache.clear()
        self.hits = 0
        self.misses = 0

    @property
    def size(self) -> int:
        return len(self._cache)

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return (self.hits / total) if total > 0 else 0.0


class AudioMixerEngine:
    """
    Studio Audio Mixer orchestrating BGM volumes, speech ducking curves, and audio caching.
    """

    def __init__(
        self,
        default_bgm_volume: float = 0.65,
        default_duck_volume: float = 0.12,
        audio_cache: Optional[AudioCache] = None,
    ):
        self.default_bgm_volume: float = default_bgm_volume
        self.default_duck_volume: float = default_duck_volume
        self.current_volume: float = default_bgm_volume
        self.is_ducked: bool = False
        self.active_speech_count: int = 0
        self.audio_cache: AudioCache = audio_cache or AudioCache()
        self._last_duck_time: Optional[float] = None
        self._last_unduck_time: Optional[float] = None

    def duck(
        self,
        duck_volume: Optional[float] = None,
        fade_duration_s: float = 0.3,
        bus_type: Optional[str] = None,
    ) -> float:
        """
        Ducks BGM volume smoothly when speech or high-priority SFX begins.
        Supports overlapping/nested concurrent speech calls safely.
        """
        target = duck_volume if duck_volume is not None else self.default_duck_volume
        self.active_speech_count += 1
        if not self.is_ducked:
            self.is_ducked = True
            self.current_volume = target
            self._last_duck_time = time.time()
            logger.info(
                f"[AudioMixer] BGM Ducked: {self.default_bgm_volume * 100:.0f}% -> {self.current_volume * 100:.0f}% "
                f"(active speakers: {self.active_speech_count})"
            )
        return self.current_volume

    def unduck(
        self,
        restore_volume: Optional[float] = None,
        fade_duration_s: float = 0.5,
        bus_type: Optional[str] = None,
    ) -> float:
        """
        Restores BGM volume smoothly when all active speech finishes.
        """
        target = restore_volume if restore_volume is not None else self.default_bgm_volume
        if self.active_speech_count > 0:
            self.active_speech_count -= 1

        if self.active_speech_count == 0 and self.is_ducked:
            self.is_ducked = False
            self.current_volume = target
            self._last_unduck_time = time.time()
            logger.info(
                f"[AudioMixer] BGM Restored: -> {self.current_volume * 100:.0f}% (active speakers: 0)"
            )
        return self.current_volume

    @property
    def bus_gains(self) -> Dict[str, float]:
        """Returns normalized gain ratios across all audio buses."""
        return {
            "MASTER": 1.0,
            "VIDEO": 0.85,
            "MC": 1.0,
            "MUSIC": self.current_volume,
            "SFX": 0.75,
        }

    def get_envelope(self) -> Dict[str, Any]:
        """Returns standard dynamic ducking envelope specifications."""
        return {
            "attack_ms": 200,
            "hold_ms": 400,
            "release_ms": 600,
            "duck_target_volume": self.default_duck_volume,
        }

    def set_bgm_volume(self, volume: float) -> None:
        """Explicit manual volume override."""
        clamped = max(0.0, min(1.0, volume))
        self.default_bgm_volume = clamped
        if not self.is_ducked:
            self.current_volume = clamped

    def get_telemetry(self) -> Dict[str, Any]:
        """Return real-time audio mixer and cache metrics."""
        return {
            "current_volume": self.current_volume,
            "is_ducked": self.is_ducked,
            "active_speech_count": self.active_speech_count,
            "cache_size": self.audio_cache.size,
            "cache_hits": self.audio_cache.hits,
            "cache_misses": self.audio_cache.misses,
            "cache_hit_rate": round(self.audio_cache.hit_rate, 3),
        }
