"""
Unit tests for ProductEngine, TimelineEngine, and ShowEngine.
"""

import asyncio
import unittest

from autolive.domain.state.show_state import ShowState, LiveStatus, ShowMode
from autolive.domain.products.product import Product, SKUVariant, Promotion
from autolive.director.director import LiveDirector
from autolive.execution.fake_executors import FakeAudioExecutor
from autolive.execution.gateway import ExecutionGateway
from autolive.engines.product_engine import ProductEngine
from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment
from autolive.engines.show_engine import ShowEngine


class TestBusinessEngines(unittest.IsolatedAsyncioTestCase):

    def test_product_engine_catalog_and_stock(self):
        engine = ProductEngine()
        p1 = Product(
            product_id="SKU_P1",
            name="Áo Thun",
            base_price=150000.0,
            variants=[SKUVariant("V1", "L", "Trắng", stock=10, price=150000.0)],
        )
        engine.add_product(p1)

        state = ShowState()
        state = engine.set_active_product("SKU_P1", state)
        self.assertEqual(state.current_product_id, "SKU_P1")
        self.assertEqual(state.stock, 10)

        # Decrement stock on purchase
        state = engine.decrement_stock("SKU_P1", quantity=3, state=state)
        self.assertEqual(state.stock, 7)

    def test_show_engine_state_transitions(self):
        show_engine = ShowEngine("SHOW_TEST_01")
        state = ShowState()

        state = show_engine.start_show(state)
        self.assertEqual(state.live_status, LiveStatus.RUNNING)
        self.assertEqual(state.show_mode, ShowMode.AUTO)

        state = show_engine.pause_show(state)
        self.assertEqual(state.live_status, LiveStatus.PAUSED)

        state = show_engine.resume_show(state)
        self.assertEqual(state.live_status, LiveStatus.RUNNING)

        state = show_engine.set_autonomous_mode(state)
        self.assertEqual(state.show_mode, ShowMode.AUTONOMOUS_TIMELINE)

        state = show_engine.stop_show(state)
        self.assertEqual(state.live_status, LiveStatus.STOPPED)

    async def test_timeline_engine_execution(self):
        director = LiveDirector()
        gateway = ExecutionGateway(director)
        audio_exec = FakeAudioExecutor(default_duration_s=0.01)
        gateway.register_executor(audio_exec)

        timeline = TimelineEngine(gateway)
        segments = [
            TimelineSegment("seg_1", "Intro", "Chào mừng đến với live", duration_s=0.01),
            TimelineSegment("seg_2", "Product", "Giới thiệu sản phẩm áo polo", duration_s=0.01),
        ]
        timeline.set_segments(segments)
        timeline.start()

        # Allow loop to cycle
        await asyncio.sleep(0.05)
        timeline.stop()

        self.assertGreaterEqual(len(audio_exec.executed_history), 1)


if __name__ == "__main__":
    unittest.main()
