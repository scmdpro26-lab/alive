"""
Unit tests for Async In-Memory EventBus.
"""

import asyncio
import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.infrastructure.event_bus import EventBus


class TestEventBus(unittest.IsolatedAsyncioTestCase):

    async def test_publish_subscribe(self):
        bus = EventBus()
        received = []

        async def on_comment(event: NormalizedEvent):
            received.append(event)

        bus.subscribe(EventType.COMMENT, on_comment)

        evt = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"text": "Test message"},
        )
        await bus.publish(evt)

        self.assertEqual(len(received), 1)
        self.assertEqual(received[0].event_id, evt.event_id)
        await bus.close()

    async def test_unsubscribe(self):
        bus = EventBus()
        received = []

        async def on_gift(event: NormalizedEvent):
            received.append(event)

        bus.subscribe(EventType.GIFT, on_gift)
        bus.unsubscribe(EventType.GIFT, on_gift)

        evt = NormalizedEvent.create(
            event_type=EventType.GIFT,
            source=EventSourceType.TIKTOK,
            payload={"gift_id": "rose"},
        )
        await bus.publish(evt)

        self.assertEqual(len(received), 0)
        await bus.close()


if __name__ == "__main__":
    unittest.main()
