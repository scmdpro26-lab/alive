"""
Mock TikTok Event Adapter for offline testing and development.
"""

from typing import Optional, List
import logging

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.integrations.tiktok.base_source import TikTokEventSource

logger = logging.getLogger(__name__)


class MockTikTokAdapter(TikTokEventSource):
    """
    Mock adapter allowing manual or automated injection of simulated TikTok events.
    """

    def __init__(self):
        super().__init__()
        self.room_id: Optional[str] = None
        self.emitted_history: List[NormalizedEvent] = []

    async def connect(self, room_id: str) -> bool:
        self.room_id = room_id
        self._is_connected = True
        logger.info(f"MockTikTokAdapter connected to room: {room_id}")
        return True

    async def disconnect(self) -> None:
        self._is_connected = False
        logger.info("MockTikTokAdapter disconnected")

    async def send_comment(self, user_name: str, text: str, user_id: str = "u_mock") -> NormalizedEvent:
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_id": user_id, "user_name": user_name, "text": text},
        )
        self.emitted_history.append(event)
        await self.emit_event(event)
        return event

    async def send_gift(self, user_name: str, gift_name: str, diamond_count: int, repeat_count: int = 1) -> NormalizedEvent:
        event = NormalizedEvent.create(
            event_type=EventType.GIFT,
            source=EventSourceType.TIKTOK,
            payload={
                "user_id": "u_gift",
                "user_name": user_name,
                "gift_name": gift_name,
                "gift_id": f"g_{gift_name.lower()}",
                "diamond_count": diamond_count,
                "repeat_count": repeat_count,
            },
        )
        self.emitted_history.append(event)
        await self.emit_event(event)
        return event

    async def send_order(self, user_name: str, product_name: str, quantity: int, total_amount: float) -> NormalizedEvent:
        event = NormalizedEvent.create(
            event_type=EventType.ORDER,
            source=EventSourceType.TIKTOK,
            payload={
                "order_id": f"ord_{len(self.emitted_history) + 1}",
                "user_id": "u_buyer",
                "user_name": user_name,
                "product_id": "SKU001",
                "product_name": product_name,
                "quantity": quantity,
                "total_amount": total_amount,
            },
        )
        self.emitted_history.append(event)
        await self.emit_event(event)
        return event

    async def send_likes(self, user_name: str, count: int = 1) -> NormalizedEvent:
        event = NormalizedEvent.create(
            event_type=EventType.LIKE,
            source=EventSourceType.TIKTOK,
            payload={"user_id": "u_liker", "user_name": user_name, "like_count": count},
        )
        self.emitted_history.append(event)
        await self.emit_event(event)
        return event
