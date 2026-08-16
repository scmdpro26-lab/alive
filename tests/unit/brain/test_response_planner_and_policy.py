"""
Unit tests for ResponsePlanner and PolicyEngine.
"""

import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.products.product import Product, SKUVariant, Promotion
from autolive.domain.state.show_state import ShowState
from autolive.brain.context.context_engine import LiveContext
from autolive.brain.intent.intent_types import IntentType, ClassifiedIntent
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.brain.policy.policy_engine import PolicyEngine


class TestPlannerAndPolicy(unittest.TestCase):

    def setUp(self):
        self.planner = ResponsePlanner()
        self.policy = PolicyEngine()

        self.v_l = SKUVariant("SKU_L", "L", "Black", stock=15, price=299000.0)
        self.v_m = SKUVariant("SKU_M", "M", "Black", stock=0, price=299000.0)
        self.product = Product(
            product_id="SKU_POLO",
            name="Áo Polo Thể Thao",
            base_price=299000.0,
            variants=[self.v_l, self.v_m],
            promotions=[Promotion("PR_35", "Giảm 35%", discount_percent=35.0)],
        )

        self.state = ShowState().with_product_update(
            product_id=self.product.product_id,
            name=self.product.name,
            price=self.product.base_price,
            stock=self.product.total_stock,
            discount_percent=35.0,
        )
        self.context = LiveContext(show_state=self.state, active_product=self.product)

    def test_plan_order_celebration_multi_actuator(self):
        intent = ClassifiedIntent(
            intent_id="int_1",
            intent_type=IntentType.ORDER_CELEBRATION,
            confidence=1.0,
            entities={"user_name": "Anh Hùng", "product_name": "Áo Polo"},
        )
        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 2)  # Audio + MC

        audio_act = next(a for a in actions if a.domain == ActionDomain.AUDIO)
        mc_act = next(a for a in actions if a.domain == ActionDomain.MC)

        self.assertEqual(audio_act.priority, AudioPriority.CRITICAL_ORDER)
        self.assertIn("Anh Hùng", audio_act.payload["text"])
        self.assertEqual(mc_act.action_type, "CELEBRATE")

    def test_plan_price_query_with_precondition(self):
        intent = ClassifiedIntent(
            intent_id="int_2",
            intent_type=IntentType.PRICE_QUERY,
            confidence=0.95,
        )
        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 1)

        act = actions[0]
        self.assertEqual(act.domain, ActionDomain.AUDIO)
        self.assertEqual(act.priority, AudioPriority.TTS_INTERACTIVE)
        self.assertIn("299.000đ", act.payload["text"])
        self.assertIn("35%", act.payload["text"])
        # Must have ProductPrecondition attached
        self.assertTrue(len(act.preconditions) >= 1)
        self.assertTrue(act.evaluate_preconditions(self.state))

    def test_plan_stock_query_variant_available(self):
        intent_l = ClassifiedIntent(
            intent_id="int_3",
            intent_type=IntentType.STOCK_QUERY,
            confidence=0.90,
            entities={"size": "L"},
        )
        actions_l = self.planner.plan_actions(intent_l, self.context)
        self.assertIn("vẫn còn hàng", actions_l[0].payload["text"])

        intent_m = ClassifiedIntent(
            intent_id="int_4",
            intent_type=IntentType.STOCK_QUERY,
            confidence=0.90,
            entities={"size": "M"},
        )
        actions_m = self.planner.plan_actions(intent_m, self.context)
        self.assertIn("tạm hết", actions_m[0].payload["text"])

    def test_policy_filter_banned_words(self):
        bad_action = ActionRequest.create(
            "TTS",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"text": "Sản phẩm này cam kết trị dứt điểm 100% bệnh đau lưng"},
        )
        is_valid, reason = self.policy.validate_action(bad_action, self.context)
        self.assertFalse(is_valid)
        self.assertIn("forbidden claim", reason)

        clean_action = ActionRequest.create(
            "TTS",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"text": "Áo chất liệu cotton thoáng mát thấm hút mồ hôi"},
        )
        is_valid_clean, _ = self.policy.validate_action(clean_action, self.context)
        self.assertTrue(is_valid_clean)


if __name__ == "__main__":
    unittest.main()
