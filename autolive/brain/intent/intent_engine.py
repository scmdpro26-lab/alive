"""
Intent Engine: Classifies normalized events into structured Intents.
Filters out low-value noise and avoids unnecessary LLM/TTS generation (Invariant 15).
"""

import re
import uuid
from typing import Optional
import logging

from autolive.domain.events.event_types import EventType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.brain.intent.intent_types import IntentType, ClassifiedIntent

logger = logging.getLogger(__name__)


class IntentEngine:
    """
    Classifies incoming Events into actionable Intents using keyword / pattern matching
    and semantic rules before submitting to Planner.
    """

    def classify_event(self, event: NormalizedEvent) -> ClassifiedIntent:
        intent_id = f"intent_{uuid.uuid4().hex[:12]}"
        trace = event.trace_context.with_intent(intent_id)

        if event.event_type == EventType.ORDER:
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.ORDER_CELEBRATION,
                confidence=1.0,
                entities=dict(event.payload),
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.GIFT:
            diamond_count = event.payload.get("diamond_count", 1)
            is_major = diamond_count >= 50
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.MAJOR_GIFT_REACTION if is_major else IntentType.GIFT_REACTION,
                confidence=1.0,
                entities=dict(event.payload),
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.FOLLOW:
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.FOLLOW_RESPONSE,
                confidence=1.0,
                entities=dict(event.payload),
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.SHARE:
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.SHARE_RESPONSE,
                confidence=1.0,
                entities=dict(event.payload),
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.LIKE:
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.SOCIAL_RESPONSE,
                confidence=0.8,
                entities=dict(event.payload),
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.COMMENT:
            return self._classify_comment(event, intent_id, trace)

        return ClassifiedIntent(
            intent_id=intent_id,
            intent_type=IntentType.IGNORE,
            confidence=1.0,
            source_event=event,
            trace_context=trace,
        )

    def _classify_comment(self, event: NormalizedEvent, intent_id: str, trace) -> ClassifiedIntent:
        text = event.payload.get("text", "").lower().strip()

        # Check Price Query
        if any(w in text for w in ["giá", "nhiêu", "bao tiền", "cost", "price", "ib giá"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.PRICE_QUERY,
                confidence=0.95,
                entities={"user_name": event.payload.get("user_name"), "query": text},
                source_event=event,
                trace_context=trace,
            )

        # Check Size / Stock Query
        size_match = re.search(r"\b(size|cỡ)\s*(s|m|l|xl|xxl|2xl|3xl|39|40|41|42)\b", text)
        if size_match or any(w in text for w in ["còn hàng", "hết hàng", "còn k", "còn ko", "còn không"]):
            entities = {"user_name": event.payload.get("user_name"), "query": text}
            if size_match:
                entities["size"] = size_match.group(2).upper()
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.STOCK_QUERY,
                confidence=0.90,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        # Check Purchase Intent
        if any(w in text for w in ["link", "mua", "đặt", "chốt", "shop", "giỏ hàng", "mua thế nào"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.PURCHASE_INTENT,
                confidence=0.90,
                entities={"user_name": event.payload.get("user_name"), "query": text},
                source_event=event,
                trace_context=trace,
            )

        # Check Low value / emojis / spam
        if len(text) <= 2 or all(c in "😂🤣❤️👍👏😍" for c in text):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.LOW_VALUE_SOCIAL,
                confidence=0.99,
                entities={"query": text},
                source_event=event,
                trace_context=trace,
            )

        # Default Social Response
        return ClassifiedIntent(
            intent_id=intent_id,
            intent_type=IntentType.SOCIAL_RESPONSE,
            confidence=0.70,
            entities={"user_name": event.payload.get("user_name"), "query": text},
            source_event=event,
            trace_context=trace,
        )
