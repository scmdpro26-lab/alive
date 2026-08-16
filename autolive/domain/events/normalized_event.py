"""
Normalized Event model representing immutable occurrences across the system.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional
import time
import uuid
import hashlib
import json

from autolive.domain.contracts.traceable import TraceContext
from autolive.domain.events.event_types import EventType, EventSourceType


@dataclass(frozen=True)
class CommentPayload:
    user_id: str
    user_name: str
    text: str
    is_subscriber: bool = False
    badge: Optional[str] = None


@dataclass(frozen=True)
class GiftPayload:
    user_id: str
    user_name: str
    gift_id: str
    gift_name: str
    diamond_count: int
    repeat_count: int = 1


@dataclass(frozen=True)
class OrderPayload:
    order_id: str
    user_id: str
    user_name: str
    product_id: str
    product_name: str
    quantity: int
    total_amount: float


@dataclass(frozen=True)
class LikePayload:
    user_id: str
    user_name: str
    like_count: int = 1
    total_likes: Optional[int] = None


@dataclass(frozen=True)
class FollowPayload:
    user_id: str
    user_name: str


@dataclass(frozen=True)
class NormalizedEvent:
    """
    Standardized, immutable Event representation emitted to the EventBus.
    Guarantees idempotency via deduplication_key.
    """
    event_id: str
    event_type: EventType
    source: EventSourceType
    payload: Dict[str, Any]
    occurred_at: float = field(default_factory=time.time)
    trace_context: TraceContext = field(default_factory=TraceContext)

    def __post_init__(self):
        # Bind event_id into trace_context if not present
        if self.trace_context.event_id != self.event_id:
            object.__setattr__(
                self,
                "trace_context",
                self.trace_context.with_event(self.event_id),
            )

    @property
    def deduplication_key(self) -> str:
        """
        Generate deterministic key for 60s deduplication window.
        """
        raw = f"{self.event_type.value}:{self.source.value}:{json.dumps(self.payload, sort_keys=True)}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    @classmethod
    def create(
        cls,
        event_type: EventType,
        source: EventSourceType,
        payload: Dict[str, Any],
        event_id: Optional[str] = None,
        correlation_id: Optional[str] = None,
    ) -> "NormalizedEvent":
        actual_event_id = event_id or f"evt_{uuid.uuid4().hex[:12]}"
        trace = TraceContext(
            correlation_id=correlation_id or f"corr_{uuid.uuid4().hex[:12]}",
            event_id=actual_event_id,
        )
        return cls(
            event_id=actual_event_id,
            event_type=event_type,
            source=source,
            payload=payload,
            occurred_at=time.time(),
            trace_context=trace,
        )
