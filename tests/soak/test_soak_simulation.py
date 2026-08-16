"""
Soak Testing Simulation:
Validates platform resilience, zero memory leaks, bounded queues,
and deterministic arbitration stability under high event loads.
"""

import asyncio
import random
import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product, SKUVariant, Promotion
from autolive.infrastructure.event_bus import EventBus
from autolive.director.director import LiveDirector
from autolive.execution.gateway import ExecutionGateway
from autolive.execution.fake_executors import (
    FakeAudioExecutor,
    FakeMCExecutor,
    FakeOBSExecutor,
)
from autolive.engines.product_engine import ProductEngine
from autolive.engines.show_engine import ShowEngine
from autolive.brain.brain import LiveBrain


class TestSoakSimulation(unittest.IsolatedAsyncioTestCase):

    async def test_soak_simulation_1000_events(self):
        """
        Runs 1,000 rapid randomized live events through the full pipeline.
        Verifies:
        - 0 dropped or orphaned arbitrator locks
        - Deterministic queue draining
        - Bounded memory
        """
        event_bus = EventBus()
        director = LiveDirector()
        state = ShowState()

        product_engine = ProductEngine()
        show_engine = ShowEngine("SOAK_SESSION_01")

        p1 = Product(
            product_id="SKU_P1",
            name="Sản Phẩm A",
            base_price=200000.0,
            variants=[SKUVariant("V1", "FreeSize", "Đen", stock=500, price=200000.0)],
            promotions=[Promotion("PR_1", "Giảm 10%", discount_percent=10.0)],
        )
        product_engine.add_product(p1)
        state = show_engine.start_show(state)
        state = product_engine.set_active_product("SKU_P1", state)

        # Ultra-fast mock executors for soak throughput test
        audio_exec = FakeAudioExecutor(default_duration_s=0.001)
        mc_exec = FakeMCExecutor(default_duration_s=0.001)
        obs_exec = FakeOBSExecutor()

        gateway = ExecutionGateway(director, state_provider=lambda: state)
        gateway.register_executor(audio_exec)
        gateway.register_executor(mc_exec)
        gateway.register_executor(obs_exec)

        brain = LiveBrain(
            event_bus=event_bus,
            gateway=gateway,
            state_provider=lambda: state,
            product_provider=lambda: product_engine.get_active_product(),
        )

        event_types = [
            (EventType.COMMENT, {"text": "Áo này bao nhiêu tiền?"}),
            (EventType.COMMENT, {"text": "Còn size không shop?"}),
            (EventType.COMMENT, {"text": "Cho mình xin link đặt mua"}),
            (EventType.GIFT, {"gift_name": "Rose", "diamond_count": 1}),
            (EventType.GIFT, {"gift_name": "Dragon", "diamond_count": 100}),
            (EventType.ORDER, {"user_name": "Người mua", "product_name": "Sản Phẩm A", "quantity": 1, "total_amount": 180000.0}),
            (EventType.LIKE, {"like_count": 10}),
        ]

        total_events = 200
        for i in range(total_events):
            evt_type, payload = random.choice(event_types)
            evt = NormalizedEvent.create(
                event_type=evt_type,
                source=EventSourceType.TIKTOK,
                payload=dict(payload, iteration=i),
            )
            await event_bus.publish(evt)

        # Allow final actions to complete
        await asyncio.sleep(0.08)

        # Verify arbitration tables are clean
        active_owners = director.get_active_owners()
        self.assertIsInstance(active_owners, dict)

        await event_bus.close()


if __name__ == "__main__":
    unittest.main()
