"""
Unit tests for Objection Handling Intent Classification and Response Planning.
"""

import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.products.product import Product
from autolive.domain.state.show_state import ShowState
from autolive.brain.context.context_engine import LiveContext
from autolive.brain.intent.intent_types import IntentType
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.planner.response_planner import ResponsePlanner


class TestObjectionHandling(unittest.TestCase):

    def setUp(self):
        self.intent_engine = IntentEngine()
        self.planner = ResponsePlanner()
        self.state = ShowState()
        self.product = Product(product_id="P1", name="Áo Polo Nam", base_price=299000.0)
        self.context = LiveContext(show_state=self.state, active_product=self.product)

    def test_classify_and_plan_price_objection(self):
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "Nam", "text": "Sao giá đắt quá vậy shop?"},
        )
        intent = self.intent_engine.classify_event(event)
        self.assertEqual(intent.intent_type, IntentType.OBJECTION_PRICE)

        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0].action_type, "TTS_OBJECTION_PRICE")
        self.assertEqual(actions[0].domain, ActionDomain.AUDIO)
        self.assertEqual(actions[0].priority, AudioPriority.COMMENT_REPLY)
        self.assertIn("voucher", actions[0].payload["text"])
        self.assertGreater(actions[0].payload["duration_s"], 0.5)

    def test_classify_and_plan_fit_objection(self):
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "Lan", "text": "Áo này mặc có nóng không shop?"},
        )
        intent = self.intent_engine.classify_event(event)
        self.assertEqual(intent.intent_type, IntentType.OBJECTION_FIT)

        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0].action_type, "TTS_OBJECTION_FIT")
        self.assertIn("thoáng mát", actions[0].payload["text"])

    def test_classify_and_plan_trust_objection(self):
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "Hùng", "text": "Hàng chính hãng không bạn ơi?"},
        )
        intent = self.intent_engine.classify_event(event)
        self.assertEqual(intent.intent_type, IntentType.OBJECTION_TRUST)

        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0].action_type, "TTS_OBJECTION_TRUST")
        self.assertIn("100% hàng chuẩn chất lượng", actions[0].payload["text"])


if __name__ == "__main__":
    unittest.main()
