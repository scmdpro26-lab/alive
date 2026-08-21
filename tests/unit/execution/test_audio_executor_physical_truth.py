"""
Unit tests for AudioExecutor with PhysicalTruthBroker.
"""

import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.audio_executor import AudioExecutor
from autolive.execution.physical_truth import PhysicalTruthBroker


class TestAudioExecutorPhysicalTruth(unittest.IsolatedAsyncioTestCase):

    async def test_audio_executor_uses_physical_truth_broker_ack(self):
        """AudioExecutor waits for PhysicalTruthBroker ACK before notifying completion."""
        tts_mock = MagicMock()
        tts_mock.synthesize = AsyncMock(return_value=b"fake_audio")

        broker = PhysicalTruthBroker()
        executor = AudioExecutor(tts_provider=tts_mock, physical_truth_broker=broker)

        action = ActionRequest.create(
            action_type="TTS_TIMELINE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_TIMELINE,
            payload={"text": "Xin chào quý khách", "duration_s": 5.0},
        )

        completed_actions = []
        executor.set_completion_callback(lambda act_id, domain: completed_actions.append(act_id))

        ok = await executor.execute(action)
        self.assertTrue(ok)

        # Before ACK, action is not yet complete
        await asyncio.sleep(0.02)
        self.assertEqual(len(completed_actions), 0)

        # Browser sends ACK
        broker.on_browser_ack(action.action_id, "PLAYBACK_ENDED")
        await asyncio.sleep(0.02)

        # Now completion callback is invoked
        self.assertEqual(len(completed_actions), 1)
        self.assertEqual(completed_actions[0], action.action_id)

    async def test_audio_executor_interrupt_cancels_broker(self):
        """Interrupting AudioExecutor cancels broker pending future."""
        tts_mock = MagicMock()
        tts_mock.synthesize = AsyncMock(return_value=b"fake_audio")

        broker = PhysicalTruthBroker()
        executor = AudioExecutor(tts_provider=tts_mock, physical_truth_broker=broker)

        action = ActionRequest.create(
            action_type="TTS_TIMELINE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_TIMELINE,
            payload={"text": "Xin chào quý khách", "duration_s": 10.0},
        )

        await executor.execute(action)
        await asyncio.sleep(0.02)
        self.assertIn(action.action_id, broker._pending)

        await executor.interrupt(action.action_id)
        self.assertNotIn(action.action_id, broker._pending)


if __name__ == "__main__":
    unittest.main()
