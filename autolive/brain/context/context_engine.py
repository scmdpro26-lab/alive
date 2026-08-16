"""
Context Engine: Aggregates real-time session, product, and conversation context.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Deque
from collections import deque
import time

from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product


@dataclass(frozen=True)
class LiveContext:
    """Immutable snapshot of the live context provided to Live Brain."""
    show_state: ShowState
    active_product: Optional[Product]
    recent_events: List[NormalizedEvent] = field(default_factory=list)
    recent_intents: List[str] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)

    @property
    def current_product_id(self) -> Optional[str]:
        return self.show_state.current_product_id

    @property
    def stock(self) -> int:
        return self.show_state.stock

    @property
    def price(self) -> float:
        return self.show_state.price


class ContextEngine:
    """
    Maintains rolling history of events and context for IntentEngine & ResponsePlanner.
    """

    def __init__(self, max_event_history: int = 20):
        self.max_event_history = max_event_history
        self._event_history: Deque[NormalizedEvent] = deque(maxlen=max_event_history)
        self._intent_history: Deque[str] = deque(maxlen=max_event_history)

    def record_event(self, event: NormalizedEvent) -> None:
        self._event_history.append(event)

    def record_intent(self, intent_name: str) -> None:
        self._intent_history.append(intent_name)

    def build_context(self, show_state: ShowState, active_product: Optional[Product] = None) -> LiveContext:
        return LiveContext(
            show_state=show_state,
            active_product=active_product,
            recent_events=list(self._event_history),
            recent_intents=list(self._intent_history),
            timestamp=time.time(),
        )
