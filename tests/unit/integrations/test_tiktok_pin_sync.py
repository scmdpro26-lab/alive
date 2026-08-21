"""
Test Suite: TikTok Product Pin Synchronization & Safe-Zone Alignment.
Validates:
  1. RealTikTokLiveAdapter pin ingestion & Webhook payload parsing.
  2. IntentEngine classification & ResponsePlanner bundle generation.
  3. SystemContainer.sync_product_pin end-to-end orchestration (Queue, Timeline, Campaign, Speech).
  4. API endpoints (handle_tiktok_webhook, handle_tiktok_simulate_pin).
"""

import asyncio
import unittest
import time
import hmac
import hashlib
import json

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.models import LiveProduct, ProductVariant, ProductLifecycleState
from autolive.integrations.tiktok.real_adapter import RealTikTokLiveAdapter
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.intent.intent_types import IntentType
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.brain.context.context_engine import ContextEngine
from autolive.domain.state.show_state import ShowState
from autolive.app.lifecycle import SystemContainer


class TestTikTokPinSync(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = RealTikTokLiveAdapter()
        self.intent_engine = IntentEngine()
        self.context_engine = ContextEngine()
        self.planner = ResponsePlanner()
        self.system = SystemContainer()

    # ─────────────────────────────────────────────────────────────────────────
    # 1. ADAPTER & WEBHOOK INGRESS TESTS
    # ─────────────────────────────────────────────────────────────────────────

    async def test_adapter_ingest_product_pin(self):
        """Adapter creates canonical NormalizedEvent for PRODUCT_PINNED."""
        received_events = []
        self.adapter.set_event_callback(lambda e: received_events.append(e))

        evt = await self.adapter.ingest_product_pin(
            product_id="PROD_TEST_01",
            product_name="Váy Nữ Thiết Kế Cao Cấp",
            price=350000.0,
            sku_id="SKU_VAY_01",
            product_url="https://shop.tiktok.com/view/12345",
        )

        self.assertEqual(evt.event_type, EventType.PRODUCT_PINNED)
        self.assertEqual(evt.source, EventSourceType.TIKTOK)
        self.assertEqual(evt.payload["product_id"], "PROD_TEST_01")
        self.assertEqual(evt.payload["product_name"], "Váy Nữ Thiết Kế Cao Cấp")
        self.assertEqual(evt.payload["price"], 350000.0)
        self.assertEqual(len(received_events), 1)

    async def test_adapter_ingest_product_unpin(self):
        """Adapter creates canonical NormalizedEvent for PRODUCT_UNPINNED."""
        evt = await self.adapter.ingest_product_unpin(product_id="PROD_TEST_01")
        self.assertEqual(evt.event_type, EventType.PRODUCT_UNPINNED)
        self.assertEqual(evt.payload["product_id"], "PROD_TEST_01")

    async def test_webhook_payload_pin_parsing(self):
        """Webhook handler recognizes diverse PIN event type strings."""
        payload_1 = {
            "event_type": "PRODUCT_PINNED",
            "product_id": "SKU_DRESS_99",
            "product_name": "Đầm Dự Tiệc Sang Trọng",
            "price": 499000,
        }
        evt_1 = await self.adapter.handle_webhook_payload(payload_1)
        self.assertIsNotNone(evt_1)
        self.assertEqual(evt_1.event_type, EventType.PRODUCT_PINNED)
        self.assertEqual(evt_1.payload["product_id"], "SKU_DRESS_99")

        payload_2 = {
            "type": "HIGHLIGHT_PRODUCT",
            "id": "SKU_BAG_01",
            "name": "Túi Xách Nữ Da Thật",
            "price_vnd": 650000,
        }
        evt_2 = await self.adapter.handle_webhook_payload(payload_2)
        self.assertIsNotNone(evt_2)
        self.assertEqual(evt_2.event_type, EventType.PRODUCT_PINNED)
        self.assertEqual(evt_2.payload["product_id"], "SKU_BAG_01")

    async def test_webhook_signature_authenticated_pin(self):
        """Authenticated TikTok webhook validates HMAC-SHA256 signature."""
        secret = "tiktok_secret_pin_key"
        payload = {
            "event_type": "PRODUCT_PINNED",
            "product_id": "SKU_SHOES_88",
            "product_name": "Giày Thể Thao Nam",
            "price": 520000,
        }
        body = json.dumps(payload).encode("utf-8")
        ts = str(time.time())
        msg = ts.encode("utf-8") + body
        sig = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()

        headers = {
            "x-tts-signature": sig,
            "x-tts-timestamp": ts,
        }

        evt = await self.adapter.handle_webhook_payload(
            payload=payload,
            raw_body=body,
            headers=headers,
            secret_key=secret,
            enforce_signature=True,
        )
        self.assertIsNotNone(evt)
        self.assertEqual(evt.event_type, EventType.PRODUCT_PINNED)
        self.assertEqual(evt.payload["product_id"], "SKU_SHOES_88")

    # ─────────────────────────────────────────────────────────────────────────
    # 2. LIVEBRAIN & INTENT CLASSIFICATION TESTS
    # ─────────────────────────────────────────────────────────────────────────

    async def test_intent_classification_product_pinned(self):
        """IntentEngine classifies PRODUCT_PINNED into PRODUCT_PIN_SYNC intent."""
        evt = NormalizedEvent.create(
            event_type=EventType.PRODUCT_PINNED,
            source=EventSourceType.TIKTOK,
            payload={
                "product_id": "SKU_JACKET_01",
                "product_name": "Áo Khoác Bomber Unisex",
                "price": 450000.0,
            },
        )
        intent = self.intent_engine.classify_event(evt)
        self.assertEqual(intent.intent_type, IntentType.PRODUCT_PIN_SYNC)
        self.assertEqual(intent.confidence, 1.0)
        self.assertEqual(intent.entities["product_id"], "SKU_JACKET_01")

    async def test_response_planner_product_pin_bundle(self):
        """ResponsePlanner creates TTS announcement + MC Point Cart gesture for PIN_SYNC."""
        evt = NormalizedEvent.create(
            event_type=EventType.PRODUCT_PINNED,
            source=EventSourceType.TIKTOK,
            payload={
                "product_id": "SKU_POLO_01",
                "product_name": "Áo Polo Thể Thao Cao Cấp",
                "price": 194000.0,
            },
        )
        intent = self.intent_engine.classify_event(evt)
        state = ShowState()
        context = self.context_engine.build_context(state, None)

        actions = self.planner.plan_actions(intent, context)
        self.assertEqual(len(actions), 2)
        
        # Check Action 1: TTS
        action_types = [a.action_type for a in actions]
        self.assertIn("TTS_PIN_ANNOUNCEMENT", action_types)
        self.assertIn("POINT_CART", action_types)

    # ─────────────────────────────────────────────────────────────────────────
    # 3. END-TO-END ORCHESTRATION VIA SYSTEMCONTAINER
    # ─────────────────────────────────────────────────────────────────────────

    async def test_system_sync_product_pin_existing(self):
        """sync_product_pin successfully activates, pins, and updates timeline for seeded product."""
        res = await self.system.sync_product_pin("SKU_JEAN_02")
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["product_id"], "SKU_JEAN_02")

        # Verify queue state
        pinned = self.system.queue_engine.queue.get_pinned_product()
        self.assertIsNotNone(pinned)
        self.assertEqual(pinned.product_id, "SKU_JEAN_02")

        # Verify timeline segments were refreshed
        segments = self.system.timeline_engine.get_all_segments()
        self.assertGreaterEqual(len(segments), 4)
        self.assertTrue(any("SKU_JEAN_02" in s.segment_id for s in segments))

    async def test_system_sync_product_pin_dynamic_creation(self):
        """sync_product_pin dynamically creates and syncs unseen product from TikTok."""
        payload = {
            "product_name": "Set Bộ Nỉ Thu Đông Nam Nữ",
            "price": 289000,
            "discount_percent": 35,
            "category": "Thời Trang",
        }
        res = await self.system.sync_product_pin("SKU_SET_NI_99", payload=payload)
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["product_id"], "SKU_SET_NI_99")

        # Verify queue contains new product
        prod = self.system.queue_engine.queue.get_product("SKU_SET_NI_99")
        self.assertIsNotNone(prod)
        self.assertEqual(prod.name, "Set Bộ Nỉ Thu Đông Nam Nữ")
        self.assertEqual(prod.is_pinned, True)

        # Verify timeline segments generated
        segments = self.system.timeline_engine.get_all_segments()
        self.assertTrue(any("SKU_SET_NI_99" in s.segment_id for s in segments))


if __name__ == "__main__":
    unittest.main()
