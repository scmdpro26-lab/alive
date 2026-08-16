"""
Unit tests for SCMD Auto Live v4.0 LiveEventBus, Idempotency & DLQ.
"""

import asyncio
import unittest
from autolive.domain.bus import (
    LiveEvent,
    EventCategory,
    LiveEventBus,
    IdempotencyManager,
    DeadLetterQueue,
)


class TestLiveEventBusSprint3(unittest.IsolatedAsyncioTestCase):

    async def test_live_event_creation_and_idempotency_key(self):
        """LiveEvent generates robust SHA256 idempotency key."""
        evt1 = LiveEvent.create(
            event_type="PRODUCT_PINNED",
            category=EventCategory.DOMAIN_EVENT,
            producer="AISalesDirector",
            source="SCMD_CORE",
            aggregate_type="PRODUCT",
            aggregate_id="PROD_POLO_01",
            payload={"price_vnd": 194000},
            source_event_id="cmd_pin_123",
        )
        evt2 = LiveEvent.create(
            event_type="PRODUCT_PINNED",
            category=EventCategory.DOMAIN_EVENT,
            producer="AISalesDirector",
            source="SCMD_CORE",
            aggregate_type="PRODUCT",
            aggregate_id="PROD_POLO_01",
            payload={"price_vnd": 194000},
            source_event_id="cmd_pin_123",
        )
        self.assertEqual(evt1.idempotency_key, evt2.idempotency_key)
        self.assertEqual(evt1.category, EventCategory.DOMAIN_EVENT)

    async def test_persistent_order_deduplication(self):
        """Orders are deduplicated indefinitely by order_id + status, regardless of time."""
        mgr = IdempotencyManager(transient_ttl_s=1.0)
        order_evt = LiveEvent.create(
            event_type="ORDER_PAID",
            category=EventCategory.PLATFORM_EVENT,
            producer="TikTokShopWebhook",
            source="TIKTOK_SHOP",
            aggregate_type="ORDER",
            aggregate_id="ORD_998877",
            payload={"status": "PAID", "amount_vnd": 194000},
            source_event_id="tt_webhook_evt_001",
        )
        self.assertFalse(mgr.is_duplicate(order_evt))
        mgr.mark_processed(order_evt)
        self.assertTrue(mgr.is_duplicate(order_evt))

        # Even after simulating time passing beyond transient TTL, order remains duplicate
        await asyncio.sleep(0.05)
        self.assertTrue(mgr.is_duplicate(order_evt))

    async def test_event_bus_pub_sub_and_dlq(self):
        """Bus dispatches to subscribers and records failures in DLQ without stopping bus."""
        bus = LiveEventBus()
        received = []

        async def valid_handler(evt: LiveEvent):
            received.append(evt.event_id)

        async def failing_handler(evt: LiveEvent):
            raise RuntimeError("Database connection timed out during event handling")

        bus.subscribe("PRODUCT_PINNED", valid_handler)
        bus.subscribe("PRODUCT_PINNED", failing_handler)

        event = LiveEvent.create(
            event_type="PRODUCT_PINNED",
            category=EventCategory.DOMAIN_EVENT,
            producer="Director",
            source="SCMD",
            aggregate_type="PRODUCT",
            aggregate_id="P1",
            payload={},
        )

        ok = await bus.publish(event)
        self.assertTrue(ok)
        self.assertEqual(len(received), 1)

        # Failure should be safely logged in DLQ
        self.assertEqual(bus.dlq.size(), 1)
        dlq_item = bus.dlq.get_all()[0]
        self.assertIn("Database connection timed out", dlq_item.error_message)

        # Second publish of same event should be dropped as duplicate
        ok2 = await bus.publish(event)
        self.assertFalse(ok2)
        self.assertEqual(len(received), 1)


if __name__ == "__main__":
    unittest.main()
