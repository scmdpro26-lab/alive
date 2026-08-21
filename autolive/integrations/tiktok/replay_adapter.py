"""
Replay TikTok Adapter using EventReplayEngine behind the standard TikTokEventSource interface.
"""

from typing import List, Optional
import logging

from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.infrastructure.event_bus import EventBus
from autolive.infrastructure.replay_engine import EventReplayEngine
from autolive.integrations.tiktok.base_source import TikTokEventSource

logger = logging.getLogger(__name__)


class ReplayTikTokAdapter(TikTokEventSource):
    """
    Adapter that feeds recorded sessions through the standard TikTokEventSource interface.
    """

    def __init__(self, event_bus: EventBus):
        super().__init__()
        self.replay_engine: EventReplayEngine = EventReplayEngine(event_bus)

    async def connect(self, jsonl_filepath: str) -> bool:
        try:
            count = self.replay_engine.load_from_jsonl(jsonl_filepath)
            self._is_connected = True
            logger.info(f"ReplayTikTokAdapter connected to file {jsonl_filepath} with {count} events")
            return True
        except Exception as e:
            logger.error(f"Failed to connect ReplayTikTokAdapter: {e}")
            self._is_connected = False
            return False

    async def disconnect(self) -> None:
        self.replay_engine.stop()
        self._is_connected = False
        logger.info("ReplayTikTokAdapter disconnected")

    async def step(self) -> Optional[NormalizedEvent]:
        """Step one event forward."""
        return await self.replay_engine.step()

    async def start_replay(self, speed_factor: float = 1.0) -> int:
        """Replay all events in background."""
        return await self.replay_engine.replay_all(speed_factor=speed_factor)
