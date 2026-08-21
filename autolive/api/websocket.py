"""
WebSocket Hub for Real-time Dashboard Streaming.
Broadcasts ShowState updates, Action Inspector events, and TikTok Live feed to Web UI.
"""

import json
import time
from typing import Set, Any, Dict
import logging

from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.app.lifecycle import system
from autolive.api.routes import get_show_state_dto, get_action_inspector_dto

logger = logging.getLogger(__name__)


class WebSocketHub:
    """
    Manages active dashboard WebSocket connections and broadcasts real-time telemetry.
    """

    def __init__(self):
        self._clients: Set[Any] = set()
        self._recent_events: list = []

    def register(self, ws: Any) -> None:
        self._clients.add(ws)
        logger.info(f"Dashboard client connected. Active clients: {len(self._clients)}")

    def unregister(self, ws: Any) -> None:
        self._clients.discard(ws)
        logger.info(f"Dashboard client disconnected. Active clients: {len(self._clients)}")

    async def broadcast(self, message: Dict[str, Any]) -> None:
        """Broadcast payload to all connected clients."""
        if not self._clients:
            return

        payload = json.dumps(message, ensure_ascii=False)
        stale_clients = []
        for client in list(self._clients):
            try:
                await client.send_text(payload)
            except Exception:
                stale_clients.append(client)

        for client in stale_clients:
            self.unregister(client)

    async def on_event_received(self, event: NormalizedEvent) -> None:
        """Invoked on every event published to EventBus."""
        evt_type = event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type)
        src = event.source.value if hasattr(getattr(event, "source", None), "value") else str(getattr(event, "source", "SYSTEM"))
        self._recent_events.append({
            "event_id": getattr(event, "event_id", "evt_unknown"),
            "event_type": evt_type,
            "source": src,
            "payload": getattr(event, "payload", {}),
            "occurred_at": getattr(event, "occurred_at", time.time()),
        })
        if len(self._recent_events) > 50:
            self._recent_events.pop(0)

        # Broadcast telemetry update
        await self.broadcast({
            "type": "EVENT_STREAM",
            "event": {
                "event_id": getattr(event, "event_id", "evt_unknown"),
                "event_type": evt_type,
                "source": src,
                "payload": getattr(event, "payload", {}),
            },
            "state": get_show_state_dto(),
            "inspector": get_action_inspector_dto(),
        })


# Global WebSocket hub
ws_hub = WebSocketHub()
system.event_bus.subscribe_all(ws_hub.on_event_received)
