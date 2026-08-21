"""
UI Executor: Coordinates browser overlay effects, like bursts, and HUD notifications via ExecutionGateway.
"""

import asyncio
import logging
from typing import Optional, Callable

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.base_executor import BaseExecutor

logger = logging.getLogger(__name__)


class UIExecutor(BaseExecutor):
    """
    Concrete UI Executor handling overlay triggers, visual banners, and chat animations.
    """

    def __init__(self, broadcast_callback: Optional[Callable] = None):
        super().__init__(ActionDomain.UI)
        self.broadcast_callback = broadcast_callback

    async def execute(self, action: ActionRequest) -> bool:
        self._current_action = action
        payload = action.payload or {}
        action_type = action.action_type

        try:
            # If broadcast callback is provided, emit websocket / SSE event to overlay clients
            if self.broadcast_callback:
                if asyncio.iscoroutinefunction(self.broadcast_callback):
                    await self.broadcast_callback(action_type, payload)
                else:
                    self.broadcast_callback(action_type, payload)

            duration_s = float(payload.get("duration_s", 0.0))
            if duration_s > 0:
                await asyncio.sleep(min(duration_s, 5.0))

            self.notify_complete(action.action_id)
            return True

        except Exception as e:
            logger.error(f"UI execution failed for action {action.action_id} ({action_type}): {e}")
            if action.lifecycle_state not in (ActionLifecycleState.FAILED, ActionLifecycleState.CANCELLED):
                try:
                    action.transition_to(ActionLifecycleState.FAILED)
                except ValueError:
                    pass
            return False

    async def interrupt(self, action_id: str) -> bool:
        self._current_action = None
        return True

    async def cancel(self, action_id: str) -> bool:
        self._current_action = None
        return True
