"""
Unit tests for SCMD Auto Live v4.0 PolicyEngineGuard, ProductQueueEngine & AISalesDirector.
"""

import unittest
from autolive.domain.models import (
    ProductVariant,
    ProductScript,
    ObjectionHandling,
    LiveProduct,
)
from autolive.domain.bus import LiveEventBus
from autolive.policy.policy_guard import PolicyEngineGuard, PolicyDecision
from autolive.engines.queue_engine import ProductQueueEngine
from autolive.director.sales_director import AISalesDirector
from autolive.ports.commerce_port import ViewerCommentEvent


class TestPolicyAndSalesDirectorSprint5(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.event_bus = LiveEventBus()
        self.queue_engine = ProductQueueEngine(event_bus=self.event_bus)
        self.policy_guard = PolicyEngineGuard(min_margin_percent=20.0, max_sale_duration_s=300.0, operating_mode="AUTONOMOUS")
        from autolive.director.director import LiveDirector
        from autolive.execution.gateway import ExecutionGateway
        from autolive.execution.commerce_executor import CommerceExecutor
        self.director_arbitrator = LiveDirector()
        self.gateway = ExecutionGateway(self.director_arbitrator)
        self.gateway.register_executor(CommerceExecutor(self.queue_engine, policy_guard=self.policy_guard))
        self.director = AISalesDirector(
            queue_engine=self.queue_engine,
            policy_guard=self.policy_guard,
            event_bus=self.event_bus,
            gateway=self.gateway,
        )

        self.prod1 = LiveProduct(
            product_id="PROD_POLO",
            name="Áo Polo Thể Thao",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=200000,
            variants=[ProductVariant("SKU_P_L", "P-L", "Polo L", price_vnd=300000, stock=10)],
            script=ProductScript(
                hook_script="Chào quý khách",
                feature_script="Vải tốt",
                tryon_script="Mặc đẹp",
                fomo_cta_script="Mua ngay",
                objection_handlings=[ObjectionHandling("giá", "PRICE_TOO_HIGH", "Giá này đã giảm 30% trực tiếp tại xưởng.")],
            ),
        )
        self.prod2 = LiveProduct(
            product_id="PROD_JEAN",
            name="Quần Jean",
            category="Thời Trang",
            base_price_vnd=400000,
            floor_price_vnd=250000,
            variants=[ProductVariant("SKU_J_30", "J-30", "Jean 30", price_vnd=400000, stock=5)],
        )

        await self.queue_engine.enqueue_product(self.prod1)
        await self.queue_engine.enqueue_product(self.prod2)
        await self.queue_engine.activate_product("PROD_POLO")

    async def test_policy_guard_evaluates_floor_price_and_modes(self):
        """PolicyGuard blocks discounts below floor price and enforces operating mode boundaries."""
        # 40% discount on 300,000 is 180,000 -> below floor 200,000 -> DENIED
        res = self.policy_guard.evaluate_flash_sale_proposal(self.prod1, proposed_discount_percent=40, duration_s=120)
        self.assertEqual(res.decision, PolicyDecision.DENY)
        self.assertIn("violates floor price", res.reason)

        # 25% discount on 300,000 is 225,000 -> above floor 200,000 in AUTONOMOUS mode -> ALLOWED
        res_ok = self.policy_guard.evaluate_flash_sale_proposal(self.prod1, proposed_discount_percent=25, duration_s=120)
        self.assertEqual(res_ok.decision, PolicyDecision.ALLOW)

        # In ASSISTED mode -> requires operator approval
        self.policy_guard.set_operating_mode("ASSISTED")
        res_assisted = self.policy_guard.evaluate_flash_sale_proposal(self.prod1, proposed_discount_percent=25, duration_s=120)
        self.assertEqual(res_assisted.decision, PolicyDecision.REQUIRE_OPERATOR_APPROVAL)

    async def test_sales_director_handles_buyer_comments_and_objections(self):
        """AudienceAgent resolves objections and purchase confirmations."""
        # 1. Purchase intent
        cmt_purchase = ViewerCommentEvent("u1", "Minh Tuấn", "Em vừa chốt 1 áo size L nha shop", 1000.0)
        dec_purchase = await self.director.handle_viewer_comment(cmt_purchase)
        self.assertIsNotNone(dec_purchase)
        self.assertEqual(dec_purchase.decision_type, "PURCHASE_INTENT")
        self.assertIn("cảm ơn bác Minh Tuấn", dec_purchase.speech_text)

        # 2. Objection resolution
        cmt_price = ViewerCommentEvent("u2", "Hà My", "Giá có bớt thêm được không ạ?", 1001.0)
        dec_price = await self.director.handle_viewer_comment(cmt_price)
        self.assertIsNotNone(dec_price)
        self.assertIn("trực tiếp tại xưởng", dec_price.speech_text)

    async def test_sales_director_stagnant_pitch_triggers_flash_sale(self):
        """Pitch lasting > 180s triggers policy-approved Flash Sale."""
        self.policy_guard.set_operating_mode("AUTONOMOUS")
        dec = await self.director.evaluate_live_cycle(pitch_duration_s=190.0)
        self.assertIsNotNone(dec)
        self.assertEqual(dec.decision_type, "FLASH_SALE")
        self.assertIn("Flash Sale giảm ngay 20%", dec.speech_text)

        # Verify product state transitioned in queue engine
        active_p = self.queue_engine.queue.get_active_product()
        self.assertEqual(active_p.current_selling_price_vnd, 240000)

    async def test_queue_engine_pinning_and_rotation(self):
        """QueueEngine pins product and rotates when product is exhausted."""
        pinned = await self.queue_engine.pin_product("PROD_POLO")
        self.assertEqual(pinned.product_id, "PROD_POLO")
        self.assertTrue(pinned.is_pinned)

        # Rotate to next product
        rotated = await self.queue_engine.rotate_to_next_product()
        self.assertEqual(rotated.product_id, "PROD_JEAN")
        self.assertTrue(rotated.is_active)


if __name__ == "__main__":
    unittest.main()
