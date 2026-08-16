"""
Event Replay Engine for Deterministic Simulation and Regression Testing.
Enables playing back historical or synthetic live stream sessions through the EventBus.
"""

import asyncio
import json
from pathlib import Path
from typing import List, Optional
import time
import logging

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.contracts.traceable import TraceContext
from autolive.infrastructure.event_bus import EventBus

logger = logging.getLogger(__name__)


class EventReplayEngine:
    """
    Replay Engine for offline simulation and regression testing (Invariants 11, 12).
    """

    def __init__(self, event_bus: EventBus):
        self.event_bus: EventBus = event_bus
        self._events: List[NormalizedEvent] = []
        self._current_index: int = 0
        self._is_running: bool = False

    def load_events(self, events: List[NormalizedEvent]) -> None:
        """Load a list of normalized events."""
        self._events = list(events)
        self._current_index = 0

    def load_from_jsonl(self, filepath: str) -> int:
        """
        Load events from a JSONL file.
        Returns count of events loaded.
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Replay file not found: {filepath}")

        events = []
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                data = json.loads(line)
                trace_data = data.get("trace_context", {})
                trace = TraceContext(
                    correlation_id=trace_data.get("correlation_id", "corr_replay"),
                    event_id=data.get("event_id"),
                )
                evt = NormalizedEvent(
                    event_id=data["event_id"],
                    event_type=EventType(data["event_type"]),
                    source=EventSourceType(data["source"]),
                    payload=data.get("payload", {}),
                    occurred_at=data.get("occurred_at", time.time()),
                    trace_context=trace,
                )
                events.append(evt)

        self.load_events(events)
        logger.info(f"Loaded {len(events)} events from {filepath}")
        return len(events)

    async def step(self) -> Optional[NormalizedEvent]:
        """
        Replay exactly one event synchronously/deterministically.
        Returns the event published, or None if reached end of stream.
        """
        if self._current_index >= len(self._events):
            return None

        event = self._events[self._current_index]
        self._current_index += 1
        await self.event_bus.publish(event)
        return event

    async def replay_all(self, speed_factor: float = 1.0) -> int:
        """
        Replay all events respecting relative timing scaled by speed_factor.
        speed_factor=10.0 means 10x faster than real-time.
        speed_factor<=0 means instantaneous playback.
        """
        self._is_running = True
        count = 0
        last_timestamp: Optional[float] = None

        while self._is_running and self._current_index < len(self._events):
            event = self._events[self._current_index]

            if speed_factor > 0 and last_timestamp is not None:
                delta = event.occurred_at - last_timestamp
                if delta > 0:
                    await asyncio.sleep(delta / speed_factor)

            last_timestamp = event.occurred_at
            await self.step()
            count += 1

        self._is_running = False
        return count

    def stop(self) -> None:
        """Stop active replay."""
        self._is_running = False

    @property
    def remaining_count(self) -> int:
        return max(0, len(self._events) - self._current_index)
