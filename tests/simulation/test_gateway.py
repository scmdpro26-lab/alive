"""
Unit tests for ExecutionGateway with FakeExecutors.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority, ActionVerdict
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.director import LiveDirector
from autolive.execution.fake_executors import FakeAudioExecutor, FakeMCExecutor, FakeOBSExecutor
from autolive.execution.gateway import ExecutionGateway


class TestExecutionGateway(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.director = LiveDirector()
        self.gateway = ExecutionGateway(self.director)

        self.audio_exec = FakeAudioExecutor(default_duration_s=0.02)
        self.mc_exec = FakeMCExecutor(default_duration_s=0.02)
        self.obs_exec = FakeOBSExecutor()

        self.gateway.register_executor(self.audio_exec)
        self.gateway.register_executor(self.mc_exec)
        self.gateway.register_executor(self.obs_exec)

    async def test_gateway_execute_and_completion_loop(self):
        """
        Tests that when an action completes on FakeAudioExecutor,
        gateway handles completion, notifies Director, and actuator is freed.
        """
        act = ActionRequest.create("TTS_01", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        decision = await self.gateway.submit_and_execute(act)

        self.assertEqual(decision.verdict, ActionVerdict.EXECUTE_NOW)
        self.assertTrue(self.audio_exec.is_busy)
        self.assertIn("AUDIO", self.director.get_active_owners())

        # Wait for simulated execution duration (0.02s) + generous buffer for Windows async loop
        await asyncio.sleep(0.08)

        # Execution completed, actuator should now be free
        self.assertFalse(self.audio_exec.is_busy)
        self.assertNotIn("AUDIO", self.director.get_active_owners())
        self.assertIn(act.action_id, self.audio_exec.executed_history)

    async def test_gateway_interrupt_and_auto_resume_loop(self):
        """
        Tests GS-01 through ExecutionGateway:
        1. Action 1 (P3, duration 0.04s) starts on Audio.
        2. Action 2 (P1, duration 0.01s) arrives at 0.005s -> interrupts Action 1.
        3. Action 2 finishes -> Action 1 is automatically resumed by gateway.
        4. Action 1 finishes.
        """
        act_p3 = ActionRequest.create(
            "TTS_LONG",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"duration_s": 0.02},
        )
        await self.gateway.submit_and_execute(act_p3)
        self.assertTrue(self.audio_exec.is_busy)

        # Order arrives shortly after
        await asyncio.sleep(0.005)
        act_p1 = ActionRequest.create(
            "ORDER_SFX",
            ActionDomain.AUDIO,
            AudioPriority.CRITICAL_ORDER,
            {"duration_s": 0.01},
        )
        dec_p1 = await self.gateway.submit_and_execute(act_p1)
        self.assertEqual(dec_p1.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertIn(act_p3.action_id, self.audio_exec.interrupted_history)

        # Wait for P1 to finish (0.01s) + P3 to resume and finish (0.02s) + margin
        await asyncio.sleep(0.12)

        # Both should be completed, no active owners remaining
        self.assertFalse(self.audio_exec.is_busy)
        self.assertNotIn("AUDIO", self.director.get_active_owners())
        self.assertEqual(self.audio_exec.executed_history.count(act_p3.action_id), 2)  # Started + Resumed


if __name__ == "__main__":
    unittest.main()
