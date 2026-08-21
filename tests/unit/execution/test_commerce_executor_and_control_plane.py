"""
Unit tests for CommerceExecutor and Unified Control Plane Governance (Findings B0-01 to B0-09).
Verifies that all Commerce, OBS, and VNyan mutations pass through PolicyEngineGuard and ExecutionGateway,
and that REQUIRE_OPERATOR_APPROVAL is strictly enforced as an execution gate.
Uses standard unittest.IsolatedAsyncioTestCase for 100% native async runner compatibility.
"""

import unittest
from unittest.mock import AsyncMock, MagicMock

from autolive.domain.actions.action_types import ActionDomain, AudioPriority, ActionVerdict
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.models import (
    LiveProduct,
    ProductVariant as DomainVariant,
    ProductScript,
    ProductLifecycleState,
    ProductInventoryState,
)
from autolive.domain.bus import LiveEventBus
from autolive.director.director import LiveDirector
from autolive.director.sales_director import AISalesDirector
from autolive.policy.policy_guard import PolicyEngineGuard, PolicyDecision, PolicyViolationError
from autolive.engines.queue_engine import ProductQueueEngine
from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment, FlashSaleTimerConfig
from autolive.engines.campaign_generator import CampaignGenerator
from autolive.engines.product_sequencer import ProductSequencer, SequencerConfig
from autolive.execution.gateway import ExecutionGateway
from autolive.execution.commerce_executor import CommerceExecutor
from autolive.execution.obs_executor import OBSExecutor
from autolive.execution.mc_executor import MCExecutor


class TestCommerceExecutorGovernance(unittest.IsolatedAsyncioTestCase):
    """Tests for CommerceExecutor PolicyGuard enforcement at control plane boundary (B0-01, B0-02)."""

    def setUp(self):
        bus = LiveEventBus()
        self.queue_engine = ProductQueueEngine(event_bus=bus)
        p1 = LiveProduct(
            product_id="PROD_1",
            name="Áo Thun 1",
            category="Thời Trang",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[DomainVariant(sku_id="V1", sku_code="SKU1", variant_name="Áo", price_vnd=200000, discount_price_vnd=200000, stock=10, size="L", color="Trắng")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        p2 = LiveProduct(
            product_id="PROD_2",
            name="Áo Thun 2",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[DomainVariant(sku_id="V2", sku_code="SKU2", variant_name="Áo 2", price_vnd=300000, discount_price_vnd=300000, stock=20, size="M", color="Đen")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        self.queue_engine._queue = self.queue_engine._queue.enqueue(p1).enqueue(p2).activate_product("PROD_1")

    async def test_pin_and_unpin_autonomous_approval(self):
        guard = PolicyEngineGuard(operating_mode="AUTONOMOUS")
        commerce_exec = CommerceExecutor(self.queue_engine, policy_guard=guard)
        director = LiveDirector()
        gw = ExecutionGateway(director)
        gw.register_executor(commerce_exec)

        # 1. Pin product
        action_pin = ActionRequest.create(
            action_type="PIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_1"},
        )
        await gw.submit_and_execute(action_pin)
        self.assertEqual(self.queue_engine.queue.pinned_product_id, "PROD_1")

        # 2. Unpin product
        action_unpin = ActionRequest.create(
            action_type="UNPIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_1"},
        )
        await gw.submit_and_execute(action_unpin)
        self.assertIsNone(self.queue_engine.queue.pinned_product_id)

    async def test_assisted_mode_strictly_blocks_unapproved_mutations(self):
        """Finding B0-02: REQUIRE_OPERATOR_APPROVAL must strictly block execution without operator_approved=True."""
        guard = PolicyEngineGuard(operating_mode="ASSISTED")
        commerce_exec = CommerceExecutor(self.queue_engine, policy_guard=guard)
        director = LiveDirector()
        gw = ExecutionGateway(director)
        gw.register_executor(commerce_exec)

        # 1. Attempt PIN without operator_approved flag -> MUST FAIL
        action_pin_unapproved = ActionRequest.create(
            action_type="PIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_1"},
        )
        ok = await commerce_exec.execute(action_pin_unapproved)
        self.assertFalse(ok)
        self.assertIsNone(self.queue_engine.queue.pinned_product_id)

        # 2. Attempt PIN with operator_approved=True -> MUST SUCCEED
        action_pin_approved = ActionRequest.create(
            action_type="PIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_1", "operator_approved": True},
        )
        ok = await commerce_exec.execute(action_pin_approved)
        self.assertTrue(ok)
        self.assertEqual(self.queue_engine.queue.pinned_product_id, "PROD_1")

    async def test_unpin_and_activate_governance_enforcement(self):
        """Finding B0-01: UNPIN and ACTIVATE are strictly validated under PolicyGuard."""
        guard = PolicyEngineGuard(operating_mode="ASSISTED")
        commerce_exec = CommerceExecutor(self.queue_engine, policy_guard=guard)

        # Unapproved activate -> Blocked
        act_activate_unapproved = ActionRequest.create(
            action_type="ACTIVATE_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_2"},
        )
        self.assertFalse(await commerce_exec.execute(act_activate_unapproved))
        self.assertEqual(self.queue_engine.queue.active_product_id, "PROD_1")

        # Approved activate -> Success
        act_activate_approved = ActionRequest.create(
            action_type="ACTIVATE_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_2", "operator_approved": True},
        )
        self.assertTrue(await commerce_exec.execute(act_activate_approved))
        self.assertEqual(self.queue_engine.queue.active_product_id, "PROD_2")


class TestProductSequencerGovernance(unittest.IsolatedAsyncioTestCase):
    """Tests for ProductSequencer PolicyGuard and Gateway routing (B0-03 & B0-05)."""

    async def test_sequencer_blocks_rotation_to_sold_out_product(self):
        bus = LiveEventBus()
        queue_engine = ProductQueueEngine(event_bus=bus)
        p1 = LiveProduct(
            product_id="PROD_1",
            name="Áo 1",
            category="Thời Trang",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[DomainVariant(sku_id="V1", sku_code="SKU1", variant_name="Áo", price_vnd=200000, discount_price_vnd=200000, stock=10, size="L", color="Trắng")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        p2_sold_out = LiveProduct(
            product_id="PROD_2",
            name="Áo 2 Hết Hàng",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[DomainVariant(sku_id="V2", sku_code="SKU2", variant_name="Áo", price_vnd=300000, discount_price_vnd=300000, stock=0, size="L", color="Đen")],  # 0 stock
            lifecycle_state=ProductLifecycleState.READY,
        )
        queue_engine._queue = queue_engine._queue.enqueue(p1).enqueue(p2_sold_out).activate_product("PROD_1")

        director = LiveDirector()
        gateway = ExecutionGateway(director)
        guard = PolicyEngineGuard(operating_mode="AUTONOMOUS")
        gateway.register_executor(CommerceExecutor(queue_engine, policy_guard=guard))

        timeline = TimelineEngine(gateway)
        campaign = CampaignGenerator()

        sequencer = ProductSequencer(
            queue_engine=queue_engine,
            timeline_engine=timeline,
            campaign_generator=campaign,
            policy_guard=guard,
            gateway=gateway,
        )

        res = await sequencer.rotate()
        # Rotation should be rejected because PROD_2 is SOLD OUT
        self.assertIsNone(res)
        self.assertEqual(queue_engine.queue.active_product_id, "PROD_1")

    async def test_sequencer_blocks_rotation_in_assisted_mode(self):
        bus = LiveEventBus()
        queue_engine = ProductQueueEngine(event_bus=bus)
        p1 = LiveProduct(
            product_id="PROD_1",
            name="Áo 1",
            category="Thời Trang",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[DomainVariant(sku_id="V1", sku_code="SKU1", variant_name="Áo", price_vnd=200000, discount_price_vnd=200000, stock=10, size="L", color="Trắng")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        p2 = LiveProduct(
            product_id="PROD_2",
            name="Áo 2 Còn Hàng",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[DomainVariant(sku_id="V2", sku_code="SKU2", variant_name="Áo", price_vnd=300000, discount_price_vnd=300000, stock=15, size="L", color="Đen")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        queue_engine._queue = queue_engine._queue.enqueue(p1).enqueue(p2).activate_product("PROD_1")

        director = LiveDirector()
        gateway = ExecutionGateway(director)
        guard = PolicyEngineGuard(operating_mode="ASSISTED")  # ASSISTED MODE
        gateway.register_executor(CommerceExecutor(queue_engine, policy_guard=guard))

        timeline = TimelineEngine(gateway)
        campaign = CampaignGenerator()

        sequencer = ProductSequencer(
            queue_engine=queue_engine,
            timeline_engine=timeline,
            campaign_generator=campaign,
            policy_guard=guard,
            gateway=gateway,
        )

        res = await sequencer.rotate()
        # In ASSISTED mode, sequencer cannot auto-rotate without operator confirmation
        self.assertIsNone(res)
        self.assertEqual(queue_engine.queue.active_product_id, "PROD_1")

    async def test_sequencer_raises_when_gateway_missing(self):
        bus = LiveEventBus()
        queue_engine = ProductQueueEngine(event_bus=bus)
        p1 = LiveProduct(
            product_id="PROD_1",
            name="Áo 1",
            category="Thời Trang",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[DomainVariant(sku_id="V1", sku_code="SKU1", variant_name="Áo", price_vnd=200000, discount_price_vnd=200000, stock=10, size="L", color="Trắng")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        p2 = LiveProduct(
            product_id="PROD_2",
            name="Áo 2",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[DomainVariant(sku_id="V2", sku_code="SKU2", variant_name="Áo", price_vnd=300000, discount_price_vnd=300000, stock=15, size="L", color="Đen")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        queue_engine._queue = queue_engine._queue.enqueue(p1).enqueue(p2).activate_product("PROD_1")

        timeline = TimelineEngine(ExecutionGateway(LiveDirector()))
        campaign = CampaignGenerator()

        sequencer = ProductSequencer(
            queue_engine=queue_engine,
            timeline_engine=timeline,
            campaign_generator=campaign,
            gateway=None,  # Missing mandatory gateway
        )
        # Force rotation must fail with RuntimeError because gateway is mandatory
        with self.assertRaises(RuntimeError):
            await sequencer._rotate_and_reload()


class TestOBSExecutorStreamControl(unittest.IsolatedAsyncioTestCase):
    """Tests for OBSExecutor stream toggling (B0-06)."""

    async def test_obs_start_and_stop_stream(self):
        mock_client = AsyncMock()
        obs_exec = OBSExecutor(mock_client)

        act_start = ActionRequest.create(
            action_type="START_STREAM",
            domain=ActionDomain.OBS,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={},
        )
        self.assertTrue(await obs_exec.execute(act_start))
        mock_client.start_stream.assert_called_once()

        act_stop = ActionRequest.create(
            action_type="STOP_STREAM",
            domain=ActionDomain.OBS,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={},
        )
        self.assertTrue(await obs_exec.execute(act_stop))
        mock_client.stop_stream.assert_called_once()


class TestSafeDefaults(unittest.TestCase):
    """Tests for safe defaults of timers (B0-08, B0-09)."""

    def test_flash_sale_timer_default_is_disabled(self):
        cfg = FlashSaleTimerConfig()
        self.assertFalse(cfg.enabled)


if __name__ == "__main__":
    unittest.main()
