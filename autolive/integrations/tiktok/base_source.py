"""
TikTok Event Source Abstract Interface.
Decouples TikTok integration from the core system (Invariant 10).
"""

from abc import ABC, abstractmethod
from typing import Optional, Callable, Coroutine, Any
import logging

from autolive.domain.events.normalized_event import NormalizedEvent

logger = logging.getLogger(__name__)

EventCallback = Callable[[NormalizedEvent], Coroutine[Any, Any, None]]


class TikTokEventSource(ABC):
    """
    Abstract interface for all TikTok event adapters (Live, Mock, Replay, Official).
    """

    def __init__(self):
        self._event_callback: Optional[EventCallback] = None
        self._is_connected: bool = False

    def set_event_callback(self, callback: EventCallback) -> None:
        """Register callback invoked whenever a normalized event is received."""
        self._event_callback = callback

    @property
    def is_connected(self) -> bool:
        return self._is_connected

    @abstractmethod
    async def connect(self, room_id: str) -> bool:
        """Connect to the live stream room."""
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from the live stream room."""
        pass

    async def emit_event(self, event: NormalizedEvent) -> None:
        """Internal dispatch to registered event callback."""
        if self._event_callback:
            try:
                await self._event_callback(event)
            except Exception as e:
                logger.error(f"Error dispatching TikTok event {event.event_id}: {e}", exc_info=True)
