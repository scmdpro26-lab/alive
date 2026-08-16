"""
Unit tests for Domain Events, Payloads, Serialization, and Traceability.
"""

import unittest
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import (
    NormalizedEvent,
    CommentPayload,
    GiftPayload,
    OrderPayload,
    LikePayload,
    FollowPayload,
)
from autolive.domain.contracts.traceable import TraceContext


class TestDomainEvents(unittest.TestCase):

    def test_create_normalized_event_with_trace(self):
        payload = {"user_id": "u1", "user_name": "Nam", "text": "Còn size L không?"}
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload=payload,
            event_id="evt_test_001",
            correlation_id="corr_test_999",
        )
        self.assertEqual(event.event_id, "evt_test_001")
        self.assertEqual(event.event_type, EventType.COMMENT)
        self.assertEqual(event.source, EventSourceType.TIKTOK)
        self.assertEqual(event.trace_context.correlation_id, "corr_test_999")
        self.assertEqual(event.trace_context.event_id, "evt_test_001")

    def test_deduplication_key_deterministic(self):
        payload1 = {"text": "Gia bao nhieu", "user_id": "u100"}
        payload2 = {"user_id": "u100", "text": "Gia bao nhieu"}  # Same payload, different key order

        event1 = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload=payload1,
        )
        event2 = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload=payload2,
        )
        self.assertEqual(event1.deduplication_key, event2.deduplication_key)

    def test_typed_payloads(self):
        comment = CommentPayload(user_id="u1", user_name="Alice", text="Hello live!")
        self.assertEqual(comment.user_name, "Alice")

        gift = GiftPayload(
            user_id="u2",
            user_name="Bob",
            gift_id="g_rose",
            gift_name="Rose",
            diamond_count=10,
            repeat_count=5,
        )
        self.assertEqual(gift.diamond_count, 10)

        order = OrderPayload(
            order_id="ord_01",
            user_id="u3",
            user_name="Charlie",
            product_id="SKU001",
            product_name="Ao Polo Nam",
            quantity=2,
            total_amount=598000.0,
        )
        self.assertEqual(order.total_amount, 598000.0)


if __name__ == "__main__":
    unittest.main()
