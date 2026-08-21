"""
Fake / Simulated Executors for deterministic testing and simulation.
Allows running the full Auto Live control loop without physical hardware/OBS/TTS.
"""

import asyncio
from typing import Dict, List, Optional
import logging

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.base_executor import BaseExecutor

logger = logging.getLogger(__name__)


class FakeAudioExecutor(BaseExecutor):
    """Simulates Audio/TTS/SFX playback."""

    def __init__(self, default_duration_s: float = 0.05, simulate_failures: bool = False):
        super().__init__(ActionDomain.AUDIO)
        self.default_duration_s = default_duration_s
        self.simulate_failures = simulate_failures
        self._current_task: Optional[asyncio.Task] = None
        self.executed_history: List[str] = []
        self.interrupted_history: List[str] = []

    async def execute(self, action: ActionRequest) -> bool:
        if self.simulate_failures:
            logger.warning(f"Simulating Audio failure for action {action.action_id}")
            action.transition_to(ActionLifecycleState.FAILED)
            return False

        self._current_action = action
        self.executed_history.append(action.action_id)
        duration = action.payload.get("duration_s", self.default_duration_s)

        # Launch async execution task
        self._current_task = asyncio.create_task(self._run_playback(action.action_id, duration))
        return True

    async def _run_playback(self, action_id: str, duration: float) -> None:
        try:
            await asyncio.sleep(duration)
            self.notify_complete(action_id)
        except asyncio.CancelledError:
            logger.debug(f"FakeAudio playback task cancelled for action {action_id}")

    async def interrupt(self, action_id: str) -> bool:
        if self._current_action and self._current_action.action_id == action_id:
            if self._current_task and not self._current_task.done():
                self._current_task.cancel()
            self.interrupted_history.append(action_id)
            self._current_action = None
            return True
        return False

    async def cancel(self, action_id: str) -> bool:
        if self._current_action and self._current_action.action_id == action_id:
            if self._current_task and not self._current_task.done():
                self._current_task.cancel()
            self._current_action = None
            return True
        return False


class FakeMCExecutor(BaseExecutor):
    """Simulates MC Video / VNyan / 3D Avatar animations."""

    def __init__(self, default_duration_s: float = 0.05):
        super().__init__(ActionDomain.MC)
        self.default_duration_s = default_duration_s
        self._current_task: Optional[asyncio.Task] = None
        self.executed_history: List[str] = []
        self.current_gesture: Optional[str] = None

    async def execute(self, action: ActionRequest) -> bool:
        self._current_action = action
        self.current_gesture = action.action_type
        self.executed_history.append(action.action_id)
        duration = action.payload.get("duration_s", self.default_duration_s)

        self._current_task = asyncio.create_task(self._run_animation(action.action_id, duration))
        return True

    async def _run_animation(self, action_id: str, duration: float) -> None:
        try:
            await asyncio.sleep(duration)
            self.notify_complete(action_id)
        except asyncio.CancelledError:
            pass

    async def interrupt(self, action_id: str) -> bool:
        if self._current_action and self._current_action.action_id == action_id:
            if self._current_task and not self._current_task.done():
                self._current_task.cancel()
            self._current_action = None
            return True
        return False

    async def cancel(self, action_id: str) -> bool:
        return await self.interrupt(action_id)


class FakeOBSExecutor(BaseExecutor):
    """Simulates OBS presentation, scene switching, and source updates."""

    def __init__(self):
        super().__init__(ActionDomain.OBS)
        self.executed_history: List[str] = []
        self.active_scene: str = "MAIN_SCENE"
        self.source_states: Dict[str, bool] = {}

    async def execute(self, action: ActionRequest) -> bool:
        self._current_action = action
        self.executed_history.append(action.action_id)

        if "scene" in action.payload:
            self.active_scene = action.payload["scene"]
        if "source" in action.payload and "visible" in action.payload:
            self.source_states[action.payload["source"]] = action.payload["visible"]

        # OBS commands execute near-instantaneously
        self.notify_complete(action.action_id)
        return True

    async def interrupt(self, action_id: str) -> bool:
        self._current_action = None
        return True

    async def cancel(self, action_id: str) -> bool:
        self._current_action = None
        return True
