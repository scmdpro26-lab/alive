"""
Unit tests for TikTok Event Adapters.
"""

import asyncio
import unittest

from autolive.domain.events.event_types import EventType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.infrastructure.event_bus import EventBus
from autolive.integrations.tiktok.mock_adapter import MockTikTokAdapter


class TestTikTokAdapters(unittest.IsolatedAsyncioTestCase):

    async def test_mock_tiktok_adapter_events(self):
        adapter = MockTikTokAdapter()
        received = []

        async def handler(event: NormalizedEvent):
            received.append(event)

        adapter.set_event_callback(handler)
        await adapter.connect("room_12345")
        self.assertTrue(adapter.is_connected)

        # Emit comment
        c_evt = await adapter.send_comment("Quang", "Áo này size bao nhiêu?")
        self.assertEqual(c_evt.event_type, EventType.COMMENT)
        self.assertEqual(len(received), 1)

        # Emit gift
        g_evt = await adapter.send_gift("Lan", "Rose", 10, repeat_count=5)
        self.assertEqual(g_evt.event_type, EventType.GIFT)
        self.assertEqual(len(received), 2)

        # Emit order
        o_evt = await adapter.send_order("Tung", "Áo Polo", 1, 299000.0)
        self.assertEqual(o_evt.event_type, EventType.ORDER)
        self.assertEqual(len(received), 3)

        await adapter.disconnect()
        self.assertFalse(adapter.is_connected)


if __name__ == "__main__":
    unittest.main()
