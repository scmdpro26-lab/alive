"""
Intent Engine: Classifies normalized events into structured Intents.
Filters out low-value noise and avoids unnecessary LLM/TTS generation (Invariant 15).
"""

import re
import uuid
import logging

from autolive.domain.events.event_types import EventType
from autolive.domain.events.normalized_event import NormalizedEvent, TraceContext
from autolive.brain.intent.intent_types import IntentType, ClassifiedIntent
from autolive.brain.intent.sanitizer import UserNameSanitizer

logger = logging.getLogger(__name__)


class IntentEngine:
    """
    Classifies incoming Events into actionable Intents using keyword / pattern matching
    and semantic rules before submitting to Planner.
    """

    def classify_event(self, event: NormalizedEvent) -> ClassifiedIntent:
        intent_id = f"intent_{uuid.uuid4().hex[:12]}"
        trace = (
            event.trace_context.with_intent(intent_id)
            if hasattr(event, "trace_context") and event.trace_context
            else TraceContext(event_id=getattr(event, "event_id", "evt_unknown"), intent_id=intent_id)
        )

        if event.event_type == EventType.ORDER:
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.ORDER_CELEBRATION,
                confidence=1.0,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.GIFT:
            diamond_count = event.payload.get("diamond_count", 1)
            is_major = diamond_count >= 50
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.MAJOR_GIFT_REACTION if is_major else IntentType.GIFT_REACTION,
                confidence=1.0,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.FOLLOW:
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.FOLLOW_RESPONSE,
                confidence=1.0,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.SHARE:
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.SHARE_RESPONSE,
                confidence=1.0,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.LIKE:
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.SOCIAL_RESPONSE,
                confidence=0.8,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.PRODUCT_PINNED:
            entities = dict(event.payload)
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.PRODUCT_PIN_SYNC,
                confidence=1.0,
                entities=entities,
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
        user_name = UserNameSanitizer.sanitize(event.payload.get("user_name"))

        # Check Objections FIRST before general queries
        if any(w in text for w in ["đắt", "chát", "mắc", "giá cao", "bớt", "đắt thế", "đắt quá"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.OBJECTION_PRICE,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )
        if any(w in text for w in ["nóng", "bí", "chật", "rộng", "vừa không", "nóng không", "nóng ko"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.OBJECTION_FIT,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )
        if any(w in text for w in ["chính hãng", "uy tín", "chuẩn", "thật không", "auth", "fake", "chính hãng không"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.OBJECTION_TRUST,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )

        # Check Price Query
        if any(w in text for w in ["giá", "nhiêu", "bao tiền", "cost", "price", "ib giá"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.PRICE_QUERY,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )

        # Check Size / Stock Query
        size_match = re.search(r"\b(size|cỡ)\s*(s|m|l|xl|xxl|2xl|3xl|39|40|41|42)\b", text)
        if size_match or any(w in text for w in ["còn hàng", "hết hàng", "còn k", "còn ko", "còn không"]):
            entities = {"user_name": user_name, "query": text}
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

        # Check Advisory / Sizing Consult (Height, Weight, Fabric, Quality)
        has_sizing_pattern = bool(re.search(r"\b(cao|nặng|1m\d{1,2}|m\d{2}|\d{2}\s*kg|\d{2}\s*ký|\d{2}\s*kí|mặc size|vừa k|vừa ko|vừa không|ôm không|rộng không)\b", text))
        has_advisory_keyword = any(w in text for w in ["chất vải", "vải gì", "co giãn", "có nhăn", "giặt máy", "chất lượng", "xuất xứ", "bảo hành"])
        if has_sizing_pattern or has_advisory_keyword:
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.ADVISORY_QUERY,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )

        # Check Purchase Intent
        if any(w in text for w in ["link", "mua", "đặt", "chốt", "giỏ hàng", "mua thế nào", "cách mua"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.PURCHASE_INTENT,
                confidence=0.90,
                entities={"user_name": user_name, "query": text},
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
            entities={"user_name": user_name, "query": text},
            source_event=event,
            trace_context=trace,
        )
