"""
Intent Types and Classified Intent Data Structures.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, Optional
import time

from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.contracts.traceable import TraceContext


class IntentType(str, Enum):
    # Commercial queries
    PRODUCT_QUERY = "PRODUCT_QUERY"
    PRICE_QUERY = "PRICE_QUERY"
    STOCK_QUERY = "STOCK_QUERY"
    SIZE_QUERY = "SIZE_QUERY"
    COLOR_QUERY = "COLOR_QUERY"
    PURCHASE_INTENT = "PURCHASE_INTENT"

    # Social & Platform interactions
    SOCIAL_RESPONSE = "SOCIAL_RESPONSE"
    LOW_VALUE_SOCIAL = "LOW_VALUE_SOCIAL"
    GIFT_REACTION = "GIFT_REACTION"
    MAJOR_GIFT_REACTION = "MAJOR_GIFT_REACTION"
    ORDER_CELEBRATION = "ORDER_CELEBRATION"
    FOLLOW_RESPONSE = "FOLLOW_RESPONSE"
    SHARE_RESPONSE = "SHARE_RESPONSE"

    # System & Control
    EMERGENCY_STOP = "EMERGENCY_STOP"
    IGNORE = "IGNORE"


@dataclass(frozen=True)
class ClassifiedIntent:
    """
    Structured representation of parsed semantic intent from an Event.
    """
    intent_id: str
    intent_type: IntentType
    confidence: float
    entities: Dict[str, Any] = field(default_factory=dict)
    source_event: Optional[NormalizedEvent] = None
    created_at: float = field(default_factory=time.time)
    trace_context: TraceContext = field(default_factory=TraceContext)
