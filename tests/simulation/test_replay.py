"""
Unit tests for EventReplayEngine.
"""

import asyncio
import tempfile
import unittest
from pathlib import Path

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.infrastructure.event_bus import EventBus
from autolive.infrastructure.replay_engine import EventReplayEngine


class TestReplayEngine(unittest.IsolatedAsyncioTestCase):

    async def test_replay_step_by_step(self):
        bus = EventBus()
        replay = EventReplayEngine(bus)

        received = []

        async def handler(event: NormalizedEvent):
            received.append(event)

        bus.subscribe(EventType.COMMENT, handler)
        bus.subscribe(EventType.ORDER, handler)

        e1 = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Msg 1"})
        e2 = NormalizedEvent.create(EventType.ORDER, EventSourceType.TIKTOK, {"order_id": "ord_1"})
        replay.load_events([e1, e2])

        self.assertEqual(replay.remaining_count, 2)

        step1 = await replay.step()
        self.assertEqual(step1.event_id, e1.event_id)
        self.assertEqual(len(received), 1)

        step2 = await replay.step()
        self.assertEqual(step2.event_id, e2.event_id)
        self.assertEqual(len(received), 2)

        step3 = await replay.step()
        self.assertIsNone(step3)
        self.assertEqual(replay.remaining_count, 0)
        await bus.close()

    async def test_replay_from_jsonl(self):
        bus = EventBus()
        replay = EventReplayEngine(bus)
        received = []

        async def handler(event: NormalizedEvent):
            received.append(event)

        bus.subscribe(EventType.GIFT, handler)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
            f.write('{"event_id":"evt_1","event_type":"GIFT","source":"TIKTOK","payload":{"gift_name":"Rose"}}\n')
            f.write('{"event_id":"evt_2","event_type":"GIFT","source":"TIKTOK","payload":{"gift_name":"Dragon"}}\n')
            temp_path = f.name

        try:
            count = replay.load_from_jsonl(temp_path)
            self.assertEqual(count, 2)
            replayed_count = await replay.replay_all(speed_factor=0)  # instantaneous
            self.assertEqual(replayed_count, 2)
            self.assertEqual(len(received), 2)
        finally:
            Path(temp_path).unlink(missing_ok=True)
            await bus.close()


if __name__ == "__main__":
    unittest.main()
