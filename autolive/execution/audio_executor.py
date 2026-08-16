"""
Audio Executor: Coordinates TTS synthesis and audio playback.
"""

import asyncio
from typing import Optional
import logging

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.base_executor import BaseExecutor
from autolive.integrations.tts.base_provider import TTSProviderInterface
from autolive.integrations.tts.canned_responses import get_canned_fallback

logger = logging.getLogger(__name__)


class AudioExecutor(BaseExecutor):
    """
    Concrete Audio Executor driving speech synthesis via TTSProviderInterface.
    """

    def __init__(self, tts_provider: TTSProviderInterface, fallback_on_error: bool = True):
        super().__init__(ActionDomain.AUDIO)
        self.tts_provider: TTSProviderInterface = tts_provider
        self.fallback_on_error: bool = fallback_on_error
        self._current_task: Optional[asyncio.Task] = None

    async def execute(self, action: ActionRequest) -> bool:
        text = action.payload.get("text", "")
        self._current_action = action

        try:
            # 1. Synthesize audio
            audio_bytes = await self.tts_provider.synthesize(
                text=text,
                voice_id=action.payload.get("voice_id"),
            )
            # 2. Simulate playback duration (e.g. text length / 15 chars per sec or payload duration)
            duration = action.payload.get("duration_s", max(0.02, len(text) * 0.005))
            self._current_task = asyncio.create_task(self._run_playback(action.action_id, duration))
            return True

        except Exception as e:
            logger.error(f"TTS synthesis failed for action {action.action_id}: {e}")
            if self.fallback_on_error:
                # Circuit breaker: fallback to canned response
                fallback_text = get_canned_fallback(action.action_type, default="Shop em xin cảm ơn quý khách ạ!")
                logger.info(f"Using canned fallback speech for action {action.action_id}: '{fallback_text}'")
                self._current_task = asyncio.create_task(self._run_playback(action.action_id, 0.02))
                return True

            action.transition_to(ActionLifecycleState.FAILED)
            return False

    async def _run_playback(self, action_id: str, duration: float) -> None:
        try:
            await asyncio.sleep(duration)
            self.notify_complete(action_id)
        except asyncio.CancelledError:
            logger.debug(f"Audio playback cancelled for action {action_id}")

    async def interrupt(self, action_id: str) -> bool:
        if self._current_action and self._current_action.action_id == action_id:
            if self._current_task and not self._current_task.done():
                self._current_task.cancel()
            self._current_action = None
            return True
        return False

    async def cancel(self, action_id: str) -> bool:
        return await self.interrupt(action_id)
