"""
Full End-to-End Test Suite for AI Auto Live Commerce Platform.
Demonstrates the complete control loop:
TikTok Adapter -> Event Bus -> Live Brain (Context/Intent/Plan/Policy) -> LiveDirector -> ExecutionGateway -> Real/Mock Executors.
"""

import asyncio
import unittest

from autolive.domain.events.event_types import EventType
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product, SKUVariant, Promotion
from autolive.infrastructure.event_bus import EventBus
from autolive.director.director import LiveDirector
from autolive.execution.gateway import ExecutionGateway
from autolive.execution.audio_executor import AudioExecutor
from autolive.execution.mc_executor import MCExecutor
from autolive.execution.obs_executor import OBSExecutor
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider
from autolive.integrations.vnyan.mock_vnyan_adapter import MockVNyanAdapter
from autolive.integrations.obs.mock_obs_adapter import MockOBSAdapter
from autolive.integrations.tiktok.mock_adapter import MockTikTokAdapter
from autolive.engines.product_engine import ProductEngine
from autolive.engines.show_engine import ShowEngine
from autolive.brain.brain import LiveBrain


class TestLiveCommercePipelineE2E(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        # 1. Event Bus
        self.event_bus = EventBus()

        # 2. Director & State
        self.director = LiveDirector()
        self.state = ShowState()

        # 3. Engines
        self.product_engine = ProductEngine()
        self.show_engine = ShowEngine("SHOW_E2E_001")

        self.polo = Product(
            product_id="SKU_POLO_01",
            name="Áo Polo Thể Thao",
            base_price=299000.0,
            variants=[
                SKUVariant("SKU_L", "L", "Black", stock=10, price=299000.0),
                SKUVariant("SKU_M", "M", "Black", stock=0, price=299000.0),
            ],
            promotions=[Promotion("PR_20", "Ưu đãi 20%", discount_percent=20.0)],
        )
        self.product_engine.add_product(self.polo)
        self.state = self.show_engine.start_show(self.state)
        self.state = self.product_engine.set_active_product("SKU_POLO_01", self.state)

        # 4. Gateway & Integration Adapters
        self.gateway = ExecutionGateway(self.director, state_provider=lambda: self.state)

        self.tts_provider = MockTTSProvider(synthesis_delay_s=0.005)
        self.vnyan_adapter = MockVNyanAdapter()
        self.obs_client = MockOBSAdapter()
        await self.vnyan_adapter.connect()
        await self.obs_client.connect()

        self.audio_exec = AudioExecutor(self.tts_provider)
        self.mc_exec = MCExecutor(self.vnyan_adapter, default_duration_s=0.02)
        self.obs_exec = OBSExecutor(self.obs_client)

        self.gateway.register_executor(self.audio_exec)
        self.gateway.register_executor(self.mc_exec)
        self.gateway.register_executor(self.obs_exec)

        # 5. Live Brain
        self.brain = LiveBrain(
            event_bus=self.event_bus,
            gateway=self.gateway,
            state_provider=lambda: self.state,
            product_provider=lambda: self.product_engine.get_active_product(),
        )

        # 6. TikTok Adapter (wires to event bus)
        self.tiktok_adapter = MockTikTokAdapter()
        self.tiktok_adapter.set_event_callback(self.event_bus.publish)
        await self.tiktok_adapter.connect("live_room_8888")

    async def asyncTearDown(self):
        await self.tiktok_adapter.disconnect()
        await self.vnyan_adapter.disconnect()
        await self.obs_client.disconnect()
        await self.event_bus.close()

    async def test_e2e_customer_price_query_flow(self):
        """
        E2E Customer asking for price:
        1. Viewer sends comment: 'Shop ơi áo giá bao nhiêu?'
        2. Ingested by TikTok Adapter -> published to EventBus.
        3. LiveBrain classifies Intent = PRICE_QUERY, plans TTS with ProductPrecondition.
        4. LiveDirector arbitrates EXECUTE_NOW.
        5. ExecutionGateway dispatches to AudioExecutor.
        6. MockTTS synthesizes answer quoting exact 299.000đ and 20% discount.
        """
        await self.tiktok_adapter.send_comment("Anh Nam", "Shop ơi áo này giá bao nhiêu ạ?")

        # Allow async pipeline loop to complete
        await asyncio.sleep(0.10)

        # Verify TTS synthesis history
        synthesized = self.tts_provider.synthesized_history
        self.assertGreaterEqual(len(synthesized), 1)
        latest_speech = synthesized[-1]
        self.assertIn("299.000đ", latest_speech)
        self.assertIn("20%", latest_speech)
        self.assertFalse(self.audio_exec.is_busy)

    async def test_e2e_order_celebration_flow(self):
        """
        E2E Order placed during live:
        1. TikTok emits Order event.
        2. LiveBrain plans multi-actuator action (Audio celebration speech + MC celebrate animation).
        3. Both actuators execute synchronously.
        4. Inventory decremented cleanly in ProductEngine & ShowState.
        """
        await self.tiktok_adapter.send_order("Chị Mai", "Áo Polo Thể Thao", 1, 239200.0)
        self.state = self.product_engine.decrement_stock("SKU_POLO_01", 1, self.state)

        await asyncio.sleep(0.10)

        # Verify Audio was synthesized
        self.assertTrue(any("Chị Mai" in s for s in self.tts_provider.synthesized_history))
        # Verify MC triggered CELEBRATE animation
        self.assertIn("CELEBRATE", self.vnyan_adapter.triggered_actions)
        # Verify inventory
        self.assertEqual(self.state.stock, 9)


if __name__ == "__main__":
    unittest.main()
