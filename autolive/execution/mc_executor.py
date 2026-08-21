"""
MC Executor: Coordinates 3D avatar / VNyan visual animations.
"""

import asyncio
from typing import Optional, Any
import logging

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.base_executor import BaseExecutor
from autolive.integrations.vnyan.base_adapter import VNyanAdapterInterface

logger = logging.getLogger(__name__)


class MCExecutor(BaseExecutor):
    """
    Concrete MC Executor driving visual animations via VNyanAdapterInterface.
    """

    def __init__(
        self,
        vnyan_adapter: VNyanAdapterInterface,
        default_duration_s: float = 0.02,
        physical_truth_broker: Optional[Any] = None,
    ):
        super().__init__(ActionDomain.MC)
        self.vnyan_adapter: VNyanAdapterInterface = vnyan_adapter
        self.default_duration_s: float = default_duration_s
        self.physical_truth_broker = physical_truth_broker
        self._current_task: Optional[asyncio.Task] = None

    async def execute(self, action: ActionRequest) -> bool:
        self._current_action = action
        gesture_name = action.action_type
        params = action.payload

        try:
            # Trigger VNyan node
            await self.vnyan_adapter.trigger_action(gesture_name, params)
            if "expression" in params:
                await self.vnyan_adapter.set_expression(params["expression"])

            duration = params.get("duration_s", self.default_duration_s)
            self._current_task = asyncio.create_task(self._run_animation_timer(action.action_id, duration))
            return True
        except Exception as e:
            logger.error(f"VNyan animation failed for action {action.action_id} ({gesture_name}): {e}")
            if action.lifecycle_state != ActionLifecycleState.FAILED:
                action.transition_to(ActionLifecycleState.FAILED)
            return False

    async def _run_animation_timer(self, action_id: str, duration: float) -> None:
        try:
            if self.physical_truth_broker and hasattr(self.physical_truth_broker, "wait_for_completion"):
                await self.physical_truth_broker.wait_for_completion(action_id, timeout_s=duration)
            else:
                await asyncio.sleep(duration)
            self.notify_complete(action_id)
        except asyncio.CancelledError:
            if self.physical_truth_broker and hasattr(self.physical_truth_broker, "cancel_pending"):
                self.physical_truth_broker.cancel_pending(action_id)

    async def interrupt(self, action_id: str) -> bool:
        if self._current_action and self._current_action.action_id == action_id:
            if self.physical_truth_broker and hasattr(self.physical_truth_broker, "cancel_pending"):
                self.physical_truth_broker.cancel_pending(action_id)
            elif self.physical_truth_broker and hasattr(self.physical_truth_broker, "cancel"):
                self.physical_truth_broker.cancel(action_id)
            if self._current_task and not self._current_task.done():
                self._current_task.cancel()
            self._current_action = None
            return True
        return False

    async def cancel(self, action_id: str) -> bool:
        return await self.interrupt(action_id)
