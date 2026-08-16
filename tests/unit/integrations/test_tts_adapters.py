"""
Unit tests for TTS Providers and AudioExecutor with Circuit Breaker.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider
from autolive.integrations.tts.canned_responses import get_canned_fallback
from autolive.execution.audio_executor import AudioExecutor


class TestTTSAdapters(unittest.IsolatedAsyncioTestCase):

    async def test_mock_tts_provider_synthesis(self):
        provider = MockTTSProvider()
        voices = provider.get_available_voices()
        self.assertGreaterEqual(len(voices), 1)

        audio_bytes = await provider.synthesize("Xin chào các bạn")
        self.assertIn(b"Xin ch\xc3\xa0o", audio_bytes)
        self.assertIn("Xin chào các bạn", provider.synthesized_history)

    async def test_audio_executor_with_canned_fallback(self):
        # Failing provider
        failing_provider = MockTTSProvider(simulate_failure=True)
        executor = AudioExecutor(failing_provider, fallback_on_error=True)

        action = ActionRequest.create(
            "ORDER_THANK_DEFAULT",
            ActionDomain.AUDIO,
            AudioPriority.CRITICAL_ORDER,
            {"text": "Cảm ơn bạn đã mua hàng"},
        )

        completed_actions = []
        executor.set_completion_callback(lambda act_id, dom: completed_actions.append(act_id))

        # Should NOT crash, but use canned response fallback
        success = await executor.execute(action)
        self.assertTrue(success)

        await asyncio.sleep(0.10)
        self.assertIn(action.action_id, completed_actions)

    async def test_canned_response_registry(self):
        fallback = get_canned_fallback("GREETING_DEFAULT")
        self.assertIn("livestream", fallback)


if __name__ == "__main__":
    unittest.main()
