"""
Physical Truth Broker: Bridges backend Executor with browser playback lifecycle.
"""

import asyncio
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

TIMEOUT_MULTIPLIER = 1.5   # wait duration_s * 1.5 + TIMEOUT_BUFFER before giving up
TIMEOUT_BUFFER_S   = 2.0   # extra buffer seconds


class PhysicalTruthBroker:
    """
    Bridges backend Executor với browser playback lifecycle.

    Khi browser phát audio/animation xong, nó gửi WebSocket message về backend.
    Handler WebSocket gọi on_browser_ack() với action_id và ack_type.
    Executor gọi wait_for_completion() để chờ ACK đó thay vì sleep cứng.

    Nếu ACK không đến trong timeout, Executor tự release (degraded mode).
    """

    def __init__(self):
        self._pending: Dict[str, asyncio.Future] = {}

    def on_browser_ack(self, action_id: str, ack_type: str) -> None:
        """
        Gọi từ WebSocket handler khi browser gửi PLAYBACK_ENDED hoặc ANIMATION_ENDED.
        ack_type: "PLAYBACK_ENDED" | "ANIMATION_ENDED" | "PLAYBACK_STARTED"
        """
        future = self._pending.get(action_id)
        if future and not future.done():
            future.set_result(ack_type)
            logger.debug(f"[PhysicalTruthBroker] ACK received: {action_id} → {ack_type}")
        else:
            logger.debug(f"[PhysicalTruthBroker] Late or unknown ACK: {action_id} ({ack_type})")

    async def wait_for_completion(
        self,
        action_id: str,
        estimated_duration_s: float = 3.0,
        timeout_s: Optional[float] = None,
    ) -> bool:
        """
        Chờ browser xác nhận playback/animation đã xong.
        Returns True nếu ACK đến đúng hạn, False nếu timeout (degraded).
        """
        effective_dur = timeout_s if timeout_s is not None else estimated_duration_s
        timeout = max(effective_dur * TIMEOUT_MULTIPLIER + TIMEOUT_BUFFER_S, 3.0)

        loop = asyncio.get_running_loop()
        future: asyncio.Future = loop.create_future()
        self._pending[action_id] = future

        try:
            ack_type = await asyncio.wait_for(future, timeout=timeout)
            logger.info(f"[PhysicalTruthBroker] Physical completion confirmed: {action_id} ({ack_type})")
            return True
        except asyncio.TimeoutError:
            logger.warning(
                f"[PhysicalTruthBroker] Timeout waiting for ACK: {action_id} "
                f"(estimated={estimated_duration_s:.1f}s, timeout={timeout:.1f}s) — releasing in degraded mode"
            )
            return False
        finally:
            self._pending.pop(action_id, None)

    def cancel(self, action_id: str) -> None:
        """Huỷ pending wait khi action bị interrupt/cancel."""
        future = self._pending.pop(action_id, None)
        if future and not future.done():
            future.cancel()

    def cancel_pending(self, action_id: str) -> None:
        self.cancel(action_id)
