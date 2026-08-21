"""
Unit tests for AI Dynamic Advisory Engine (AI Dynamic Brain 2.0).
Verifies sizing consultation (RAG), stock awareness, FAQ/material Q&A, and ResponsePlanner wiring.
"""

import unittest

from autolive.domain.products.product import Product, SKUVariant, SellingPoint, FAQItem
from autolive.brain.advisory.advisory_engine import (
    AdvisoryEngine,
    RuleRAGAdvisoryProvider,
    LLMAdvisoryProvider,
)
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.intent.intent_types import IntentType, ClassifiedIntent
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.brain.context.context_engine import LiveContext
from autolive.domain.state.show_state import ShowState
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.events.event_types import EventType, EventSourceType


class TestAdvisoryEngine(unittest.TestCase):

    def setUp(self):
        self.product = Product(
            product_id="PROD_POLO_01",
            name="Áo Polo Nam Classic",
            base_price=299000.0,
            variants=[
                SKUVariant(sku_id="SKU_S", size="S", color="Trắng", stock=15, price=299000.0),
                SKUVariant(sku_id="SKU_M", size="M", color="Trắng", stock=25, price=299000.0),
                SKUVariant(sku_id="SKU_L", size="L", color="Trắng", stock=30, price=299000.0),
                SKUVariant(sku_id="SKU_XL", size="XL", color="Trắng", stock=0, price=299000.0),  # Out of stock
                SKUVariant(sku_id="SKU_XXL", size="XXL", color="Trắng", stock=10, price=299000.0),
            ],
            selling_points=[
                SellingPoint(title="Chất liệu", description="100% cotton cá sấu thoáng khí co giãn 4 chiều, không xù lông"),
            ],
            faqs=[
                FAQItem(
                    question="Áo giặt máy có bị giãn không?",
                    answer="Dạ áo vải cotton cao cấp dệt sợi gai chéo nên giặt máy thoải mái không lo bai dão hay xù lông nha anh!",
                    keywords=["giặt", "giặt máy", "bai", "dão"],
                ),
            ],
        )
        self.engine = AdvisoryEngine()

    def test_height_weight_sizing_consultation_in_stock(self):
        """Test recommending size L for 1m70 65kg with in-stock variant."""
        res = self.engine.consult("em cao 1m70 nặng 65kg mặc size gì vừa ạ", "Minh Hoàng", self.product)
        self.assertIsNotNone(res)
        self.assertEqual(res.suggested_size, "L")
        self.assertEqual(res.source, "RULE_RAG")
        self.assertIn("size L", res.answer)
        self.assertIn("Minh Hoàng", res.answer)
        self.assertIn("còn sẵn hàng", res.answer)

    def test_height_weight_sizing_consultation_out_of_stock(self):
        """Test recommending size XL for 72kg when XL is out of stock."""
        res = self.engine.consult("m75 72kg mặc size nào", "Tuấn Anh", self.product)
        self.assertIsNotNone(res)
        self.assertEqual(res.suggested_size, "XL")
        self.assertIn("size XL", res.answer)
        self.assertIn("sắp hết", res.answer)

    def test_specific_size_query(self):
        """Test asking if size M is in stock."""
        res = self.engine.consult("size M còn không shop", "Phương Thảo", self.product)
        self.assertIsNotNone(res)
        self.assertEqual(res.suggested_size, "M")
        self.assertEqual(res.stock_available, 25)
        self.assertIn("25 cái", res.answer)

    def test_faq_and_material_matching(self):
        """Test answering question about fabric and washing from FAQs."""
        res = self.engine.consult("áo này giặt máy có bị bai không shop", "Hùng Dũng", self.product)
        self.assertIsNotNone(res)
        self.assertIn("giặt máy thoải mái", res.answer)

    def test_intent_classification_advisory_query(self):
        """Test that IntentEngine classifies height/weight consult as ADVISORY_QUERY."""
        intent_engine = IntentEngine()
        evt = NormalizedEvent(
            event_id="evt_cmt_size_01",
            source=EventSourceType.TIKTOK,
            event_type=EventType.COMMENT,
            payload={"user_name": "Quang Minh", "text": "cao 1m68 58 ký mặc cỡ nào shop ơi"},
        )
        intent = intent_engine.classify_event(evt)
        self.assertEqual(intent.intent_type, IntentType.ADVISORY_QUERY)
        self.assertEqual(intent.entities["user_name"], "Quang Minh")

    def test_response_planner_generates_advisory_actions(self):
        """Test that ResponsePlanner generates TTS_ADVISORY_ANSWER and POINT_CART gesture."""
        planner = ResponsePlanner()
        intent = ClassifiedIntent(
            intent_id="intent_adv_01",
            intent_type=IntentType.ADVISORY_QUERY,
            confidence=0.95,
            entities={"user_name": "Bảo Nam", "query": "1m72 66kg mặc size gì"},
        )
        from autolive.domain.state.show_state import ProductSlice
        ctx = LiveContext(
            show_state=ShowState(product_slice=ProductSlice(current_product_id=self.product.product_id)),
            active_product=self.product,
        )

        actions = planner.plan_actions(intent, ctx)
        self.assertEqual(len(actions), 2)
        audio_act = next(a for a in actions if a.domain.value == "AUDIO")
        mc_act = next(a for a in actions if a.domain.value == "MC")

        self.assertEqual(audio_act.action_type, "TTS_ADVISORY_ANSWER")
        self.assertIn("size L", audio_act.payload["text"])
        self.assertEqual(mc_act.action_type, "POINT_CART")

    def test_llm_advisory_provider_fallback(self):
        """Test that LLMAdvisoryProvider falls back safely to RuleRAG."""
        provider = LLMAdvisoryProvider()
        res = provider.advise("1m60 50kg mặc size gì", "Hà", self.product)
        self.assertIsNotNone(res)
        self.assertEqual(res.suggested_size, "S")


if __name__ == "__main__":
    unittest.main()
