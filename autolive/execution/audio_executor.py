"""
Audio Executor: Coordinates TTS synthesis, studio audio mixer auto-ducking, and playback.
"""

import asyncio
from typing import Optional, Any
import logging

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.base_executor import BaseExecutor
from autolive.integrations.tts.base_provider import TTSProviderInterface
from autolive.integrations.tts.canned_responses import get_canned_fallback
from autolive.engines.audio_mixer import AudioMixerEngine

logger = logging.getLogger(__name__)


class AudioExecutor(BaseExecutor):
    """
    Concrete Audio Executor driving speech synthesis via TTSProviderInterface
    and controlling studio BGM volume with automatic ducking/unducking.
    """

    def __init__(
        self,
        tts_provider: TTSProviderInterface,
        fallback_on_error: bool = True,
        audio_mixer: Optional[AudioMixerEngine] = None,
        audio_director: Optional[Any] = None,
        physical_truth_broker: Optional[Any] = None,
    ):
        super().__init__(ActionDomain.AUDIO)
        self.tts_provider: TTSProviderInterface = tts_provider
        self.fallback_on_error: bool = fallback_on_error
        self.audio_mixer: AudioMixerEngine = audio_mixer or AudioMixerEngine()
        self.audio_director = audio_director
        self.physical_truth_broker = physical_truth_broker
        self._current_task: Optional[asyncio.Task] = None

    async def execute(self, action: ActionRequest) -> bool:
        text = action.payload.get("text", "")
        voice_id = action.payload.get("voice_id")
        self._current_action = action

        try:
            # 1. Check in-memory audio cache for 0ms retrieval
            audio_bytes = self.audio_mixer.audio_cache.get(text, voice_id)
            if audio_bytes is None:
                audio_bytes = await self.tts_provider.synthesize(
                    text=text,
                    voice_id=voice_id,
                )
                self.audio_mixer.audio_cache.put(text, audio_bytes, voice_id)

            # 2. Duck background music smoothly
            self.audio_mixer.duck()

            # 3. Simulate/Run playback duration
            duration = action.payload.get("duration_s", max(0.02, len(text) * 0.005))
            self._current_task = asyncio.create_task(self._run_playback(action.action_id, duration))
            return True

        except Exception as e:
            logger.error(f"TTS synthesis failed for action {action.action_id}: {e}")
            if self.fallback_on_error:
                # Circuit breaker: fallback to canned response
                fallback_text = get_canned_fallback(action.action_type, default="Shop em xin cảm ơn quý khách ạ!")
                logger.info(f"Using canned fallback speech for action {action.action_id}: '{fallback_text}'")
                self.audio_mixer.duck()
                self._current_task = asyncio.create_task(self._run_playback(action.action_id, 0.02))
                return True

            action.transition_to(ActionLifecycleState.FAILED)
            return False

    async def _run_playback(self, action_id: str, duration: float) -> None:
        try:
            if self.physical_truth_broker and hasattr(self.physical_truth_broker, "wait_for_completion"):
                await self.physical_truth_broker.wait_for_completion(action_id, timeout_s=duration)
            else:
                await asyncio.sleep(duration)
            self.audio_mixer.unduck()
            self.notify_complete(action_id)
        except asyncio.CancelledError:
            if self.physical_truth_broker and hasattr(self.physical_truth_broker, "cancel_pending"):
                self.physical_truth_broker.cancel_pending(action_id)
            self.audio_mixer.unduck()
            logger.debug(f"Audio playback cancelled for action {action_id}")

    async def interrupt(self, action_id: str) -> bool:
        if self._current_action and self._current_action.action_id == action_id:
            if self.physical_truth_broker and hasattr(self.physical_truth_broker, "cancel_pending"):
                self.physical_truth_broker.cancel_pending(action_id)
            elif self.physical_truth_broker and hasattr(self.physical_truth_broker, "cancel"):
                self.physical_truth_broker.cancel(action_id)
            if self._current_task and not self._current_task.done():
                self._current_task.cancel()
            self.audio_mixer.unduck()
            self._current_action = None
            return True
        return False

    async def cancel(self, action_id: str) -> bool:
        return await self.interrupt(action_id)
