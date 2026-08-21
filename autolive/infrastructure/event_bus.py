"""
Simple In-Memory Async Event Bus for SCMD Auto Live.
Pure Python standard library implementation using asyncio.

Architectural Guidance:
  - SimpleEventBus (here): Lightweight pub/sub dispatcher intended for testing, simulation runners,
    and offline telemetry replay without deduplication overhead.
  - LiveEventBus (in autolive.domain.bus): Production domain event bus with full Idempotency deduplication,
    Dead-Letter Queue (DLQ), sliding-window cache pruning, and event history tracking.
"""

import asyncio
from collections import defaultdict
from typing import Callable, Coroutine, Dict, List, Set, Any
import logging

from autolive.domain.events.event_types import EventType
from autolive.domain.events.normalized_event import NormalizedEvent

logger = logging.getLogger(__name__)

EventHandler = Callable[[NormalizedEvent], Coroutine[Any, Any, None]]


class SimpleEventBus:
    """
    Lightweight in-memory asynchronous Event Bus supporting Pub/Sub semantics by EventType.
    Thread-safe within the running asyncio event loop.
    Intended for unit testing, test replay harnesses, and simple simulation pipelines.
    """

    def __init__(self):
        self._subscribers: Dict[EventType, Set[EventHandler]] = defaultdict(set)
        self._global_subscribers: Set[EventHandler] = set()
        self._is_running: bool = True

    def subscribe(self, event_type: EventType, handler: EventHandler) -> None:
        """Subscribe a handler to a specific EventType."""
        self._subscribers[event_type].add(handler)

    def subscribe_all(self, handler: EventHandler) -> None:
        """Subscribe a handler to all EventTypes (for logging/audit/replay)."""
        self._global_subscribers.add(handler)

    def unsubscribe(self, event_type: EventType, handler: EventHandler) -> None:
        """Unsubscribe a handler from a specific EventType."""
        if handler in self._subscribers[event_type]:
            self._subscribers[event_type].remove(handler)

    def unsubscribe_all(self, handler: EventHandler) -> None:
        """Unsubscribe a handler from all subscriptions."""
        if handler in self._global_subscribers:
            self._global_subscribers.remove(handler)
        for handlers in self._subscribers.values():
            handlers.discard(handler)

    async def publish(self, event: NormalizedEvent) -> None:
        """
        Publish an event to all matched subscribers asynchronously.
        Does not block other subscribers if one subscriber throws an exception.
        """
        if not self._is_running:
            return

        handlers = list(self._subscribers[event.event_type]) + list(self._global_subscribers)
        if not handlers:
            return

        tasks = []
        for handler in handlers:
            tasks.append(self._safe_invoke(handler, event))

        await asyncio.gather(*tasks, return_exceptions=True)

    async def _safe_invoke(self, handler: EventHandler, event: NormalizedEvent) -> None:
        try:
            await handler(event)
        except Exception as e:
            logger.error(
                f"Error executing event handler {handler.__name__} for event {event.event_id}: {e}",
                exc_info=True,
            )

    async def close(self) -> None:
        """Gracefully shutdown the event bus."""
        self._is_running = False
        self._subscribers.clear()
        self._global_subscribers.clear()


# Backward-compatible alias for existing tests and simulation scripts
EventBus = SimpleEventBus
