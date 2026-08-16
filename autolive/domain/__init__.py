"""
Pure Domain Layer for AI Auto Live Commerce Platform.

This package contains domain models, state representations, contracts, and invariants.
It MUST NOT import any third-party infrastructure or integration libraries (e.g. obsws, TikTokLive, sounddevice).
"""

from autolive.domain.contracts.traceable import TraceContext
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest, ActionOwnership
from autolive.domain.actions.action_decision import ActionDecision
from autolive.domain.state.show_state import (
    ShowState,
    ShowMode,
    LiveStatus,
    MCState,
    AssistantState,
)
from autolive.domain.products.product import (
    Product,
    SKUVariant,
    StockInfo,
    Promotion,
)

__all__ = [
    "TraceContext",
    "EventType",
    "EventSourceType",
    "NormalizedEvent",
    "ActionDomain",
    "AudioPriority",
    "ActionVerdict",
    "ActionLifecycleState",
    "ActionRequest",
    "ActionOwnership",
    "ActionDecision",
    "ShowState",
    "ShowMode",
    "LiveStatus",
    "MCState",
    "AssistantState",
    "Product",
    "SKUVariant",
    "StockInfo",
    "Promotion",
]
