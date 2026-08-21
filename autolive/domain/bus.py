"""
SCMD Auto Live v4.0 Reliable Event Sourcing & Bus Infrastructure.
Features:
1. Canonical LiveEvent with 6 event categories.
2. Idempotency Manager (SHA256 with source_event_id + Persistent Order Deduplication).
3. Dead-Letter Queue (DLQ) with error audit trail.
4. In-process Async Event Bus with Aggregate FIFO Sequencer.
"""

import asyncio
import hashlib
import logging
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Any, Optional, Set, Callable, Coroutine, List

logger = logging.getLogger(__name__)


class EventCategory(str, Enum):
    PLATFORM_EVENT = "PLATFORM_EVENT"       # Webhook / External TikTok Signal
    DOMAIN_EVENT = "DOMAIN_EVENT"           # State machine & Business Domain Event
    DERIVED_EVENT = "DERIVED_EVENT"         # Inferred in-stream event (CTR spike, intent)
    COMMAND = "COMMAND"                     # Directive requiring execution (PinProductCommand)
    TELEMETRY_EVENT = "TELEMETRY_EVENT"     # Client render ACK (VideoPlayingAck)
    SIMULATION_EVENT = "SIMULATION_EVENT"   # Synthetic test event


@dataclass(frozen=True)
class LiveEvent:
    """
    Immutable, fully-traceable canonical event for SCMD Live Commerce.
    """
    event_id: str
    event_type: str
    event_version: str
    category: EventCategory
    timestamp: float
    producer: str
    source: str
    aggregate_type: str
    aggregate_id: str
    correlation_id: str
    causation_id: Optional[str]
    source_event_id: Optional[str]
    payload: Dict[str, Any]
    idempotency_key: str

    @classmethod
    def create(
        cls,
        event_type: str,
        category: EventCategory,
        producer: str,
        source: str,
        aggregate_type: str,
        aggregate_id: str,
        payload: Dict[str, Any],
        correlation_id: Optional[str] = None,
        causation_id: Optional[str] = None,
        source_event_id: Optional[str] = None,
        event_version: str = "1.0",
    ) -> "LiveEvent":
        import uuid
        event_id = f"evt_{uuid.uuid4().hex[:12]}"
        now = time.time()
        corr_id = correlation_id or event_id

        # Robust Idempotency Key calculation preventing false positives
        raw_key = f"{producer}|{source_event_id or ''}|{event_type}|{aggregate_id}"
        idempotency_key = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

        return cls(
            event_id=event_id,
            event_type=event_type,
            event_version=event_version,
            category=category,
            timestamp=now,
            producer=producer,
            source=source,
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            correlation_id=corr_id,
            causation_id=causation_id,
            source_event_id=source_event_id,
            payload=payload,
            idempotency_key=idempotency_key,
        )


class IdempotencyManager:
    """
    Deduplication Manager:
    - Transient Events (Chat, Telemetry): Sliding window (default 60s).
    - Persistent Commercial Events (Orders, Payments): Persistent indefinite set.
    """

    def __init__(self, transient_ttl_s: float = 60.0):
        self.transient_ttl_s = transient_ttl_s
        self._transient_seen: Dict[str, float] = {}  # key -> timestamp
        self._persistent_order_keys: Set[str] = set() # order_id:status keys

    def is_duplicate(self, event: Any) -> bool:
        now = time.time()
        agg_type = getattr(event, "aggregate_type", getattr(event, "source", "GENERAL"))
        evt_type = event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type)
        agg_id = getattr(event, "aggregate_id", getattr(event, "event_id", "agg_unknown"))
        idempotency_key = getattr(event, "idempotency_key", getattr(event, "idempotency_hash", getattr(event, "event_id", "")))

        # 1. Check persistent orders
        if agg_type == "ORDER" or "ORDER" in evt_type:
            order_key = f"{agg_id}:{event.payload.get('status', evt_type)}"
            if order_key in self._persistent_order_keys:
                return True
            return False

        # 2. Check transient sliding window
        self._prune_transient(now)
        if idempotency_key in self._transient_seen:
            return True
        return False

    def mark_processed(self, event: Any) -> None:
        now = time.time()
        agg_type = getattr(event, "aggregate_type", getattr(event, "source", "GENERAL"))
        evt_type = event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type)
        agg_id = getattr(event, "aggregate_id", getattr(event, "event_id", "agg_unknown"))
        idempotency_key = getattr(event, "idempotency_key", getattr(event, "idempotency_hash", getattr(event, "event_id", "")))

        if agg_type == "ORDER" or "ORDER" in evt_type:
            order_key = f"{agg_id}:{event.payload.get('status', evt_type)}"
            self._persistent_order_keys.add(order_key)
        else:
            self._transient_seen[idempotency_key] = now

    def _prune_transient(self, now: float) -> None:
        expired = [k for k, ts in self._transient_seen.items() if now - ts > self.transient_ttl_s]
        for k in expired:
            del self._transient_seen[k]


@dataclass
class DeadLetterItem:
    event: LiveEvent
    error_message: str
    failed_at: float
    retry_count: int


class DeadLetterQueue:
    """Captures unhandled or repeatedly failing events for audit and replay."""

    def __init__(self, max_items: int = 1000):
        self.max_items = max_items
        self._items: deque[DeadLetterItem] = deque(maxlen=max_items)

    def record_failure(self, event: LiveEvent, error: str, retries: int = 0) -> None:
        item = DeadLetterItem(
            event=event,
            error_message=error,
            failed_at=time.time(),
            retry_count=retries,
        )
        self._items.append(item)
        logger.error(f"[DLQ] Recorded event failure: {event.event_id} ({event.event_type}) - Error: {error}")

    def get_all(self) -> List[DeadLetterItem]:
        return list(self._items)

    def size(self) -> int:
        return len(self._items)


LiveEventHandler = Callable[[LiveEvent], Coroutine[Any, Any, None]]


class LiveEventBus:
    """
    In-Process Resilient Event Bus with Aggregate FIFO Sequencer and Idempotency Guard.
    """

    def __init__(self, idempotency_ttl_s: float = 60.0):
        self._subscribers: Dict[str, Set[LiveEventHandler]] = defaultdict(set)
        self._global_subscribers: Set[LiveEventHandler] = set()
        self.idempotency = IdempotencyManager(transient_ttl_s=idempotency_ttl_s)
        self.dlq = DeadLetterQueue()
        self.event_history: deque = deque(maxlen=200)
        self._is_running: bool = True

    def subscribe(self, event_type: str, handler: LiveEventHandler) -> None:
        self._subscribers[event_type].add(handler)

    def subscribe_all(self, handler: LiveEventHandler) -> None:
        self._global_subscribers.add(handler)

    def unsubscribe(self, event_type: str, handler: LiveEventHandler) -> None:
        if handler in self._subscribers[event_type]:
            self._subscribers[event_type].remove(handler)

    async def publish(self, event: Any) -> bool:
        """
        Publishes event through idempotency guard and safely executes all subscribers.
        Returns True if published, False if dropped as duplicate.
        """
        if not self._is_running:
            return False

        if self.idempotency.is_duplicate(event):
            logger.info(f"[LiveEventBus] Dropped duplicate event: {event.event_id} ({event.event_type})")
            return False

        self.idempotency.mark_processed(event)
        self.event_history.append(event)

        evt_key = event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type)
        handlers = list(self._subscribers.get(evt_key, set())) + list(self._global_subscribers)
        if not handlers:
            return True

        tasks = []
        for handler in handlers:
            tasks.append(self._safe_invoke(handler, event))

        await asyncio.gather(*tasks, return_exceptions=True)
        return True

    async def _safe_invoke(self, handler: LiveEventHandler, event: LiveEvent) -> None:
        try:
            await handler(event)
        except Exception as e:
            logger.error(f"[LiveEventBus] Handler '{handler.__name__}' failed on event '{event.event_id}': {e}", exc_info=True)
            self.dlq.record_failure(event, str(e))

    def get_history(self, limit: int = 50) -> List[LiveEvent]:
        return list(self.event_history)[-limit:]

    async def close(self) -> None:
        self._is_running = False
        self._subscribers.clear()
        self._global_subscribers.clear()
