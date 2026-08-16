"""
OBS Executor: Coordinates scene transitions and presentation layers.
"""

import logging

from autolive.domain.actions.action_types import ActionDomain
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.base_executor import BaseExecutor
from autolive.integrations.obs.base_client import OBSClientInterface

logger = logging.getLogger(__name__)


class OBSExecutor(BaseExecutor):
    """
    Concrete OBS Executor driving presentation changes via OBSClientInterface.
    """

    def __init__(self, obs_client: OBSClientInterface):
        super().__init__(ActionDomain.OBS)
        self.obs_client: OBSClientInterface = obs_client

    async def execute(self, action: ActionRequest) -> bool:
        self._current_action = action
        payload = action.payload

        try:
            if "scene" in payload:
                await self.obs_client.set_current_program_scene(payload["scene"])

            if "source" in payload and "visible" in payload:
                scene = payload.get("target_scene", "LIVE_MAIN")
                await self.obs_client.set_source_visibility(scene, payload["source"], payload["visible"])

            if "input" in payload and "settings" in payload:
                await self.obs_client.set_input_settings(payload["input"], payload["settings"])

            self.notify_complete(action.action_id)
            return True
        except Exception as e:
            logger.error(f"OBS scene execution failed for action {action.action_id}: {e}")
            if action.lifecycle_state != ActionLifecycleState.FAILED:
                action.transition_to(ActionLifecycleState.FAILED)
            return False

    async def interrupt(self, action_id: str) -> bool:
        self._current_action = None
        return True

    async def cancel(self, action_id: str) -> bool:
        self._current_action = None
        return True
