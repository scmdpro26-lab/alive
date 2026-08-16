"""
Unit tests for ContextEngine and IntentEngine.
"""

import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product
from autolive.brain.context.context_engine import ContextEngine
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.intent.intent_types import IntentType


class TestIntentAndContext(unittest.TestCase):

    def setUp(self):
        self.context_engine = ContextEngine()
        self.intent_engine = IntentEngine()

    def test_classify_order_intent(self):
        evt = NormalizedEvent.create(
            EventType.ORDER,
            EventSourceType.TIKTOK,
            {"user_name": "Tuan", "product_name": "Áo Polo", "total_amount": 299000.0},
        )
        intent = self.intent_engine.classify_event(evt)
        self.assertEqual(intent.intent_type, IntentType.ORDER_CELEBRATION)
        self.assertEqual(intent.confidence, 1.0)

    def test_classify_gift_intent(self):
        small_gift = NormalizedEvent.create(
            EventType.GIFT,
            EventSourceType.TIKTOK,
            {"gift_name": "Rose", "diamond_count": 5},
        )
        intent_small = self.intent_engine.classify_event(small_gift)
        self.assertEqual(intent_small.intent_type, IntentType.GIFT_REACTION)

        big_gift = NormalizedEvent.create(
            EventType.GIFT,
            EventSourceType.TIKTOK,
            {"gift_name": "Universe", "diamond_count": 500},
        )
        intent_big = self.intent_engine.classify_event(big_gift)
        self.assertEqual(intent_big.intent_type, IntentType.MAJOR_GIFT_REACTION)

    def test_classify_comment_intents(self):
        # Price
        evt_price = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Shop ơi áo này giá bao nhiêu?"})
        self.assertEqual(self.intent_engine.classify_event(evt_price).intent_type, IntentType.PRICE_QUERY)

        # Stock / Size
        evt_size = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Còn size XL màu đen không?"})
        intent_size = self.intent_engine.classify_event(evt_size)
        self.assertEqual(intent_size.intent_type, IntentType.STOCK_QUERY)
        self.assertEqual(intent_size.entities.get("size"), "XL")

        # Purchase Intent
        evt_buy = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Cho mình xin link mua với ạ"})
        self.assertEqual(self.intent_engine.classify_event(evt_buy).intent_type, IntentType.PURCHASE_INTENT)

        # Emoji / Spam
        evt_emoji = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "😂😂😂"})
        self.assertEqual(self.intent_engine.classify_event(evt_emoji).intent_type, IntentType.LOW_VALUE_SOCIAL)

    def test_context_engine_history(self):
        e1 = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Hi"})
        e2 = NormalizedEvent.create(EventType.LIKE, EventSourceType.TIKTOK, {"like_count": 1})

        self.context_engine.record_event(e1)
        self.context_engine.record_event(e2)
        self.context_engine.record_intent("GREETING")

        state = ShowState().with_product_update("SKU001", "Ao Polo", 299000.0, 10)
        ctx = self.context_engine.build_context(state)

        self.assertEqual(len(ctx.recent_events), 2)
        self.assertEqual(len(ctx.recent_intents), 1)
        self.assertEqual(ctx.current_product_id, "SKU001")
        self.assertEqual(ctx.stock, 10)


if __name__ == "__main__":
    unittest.main()
