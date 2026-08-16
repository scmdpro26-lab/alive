"""
Unit tests for VNyan Avatar Adapters and MCExecutor.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.integrations.vnyan.mock_vnyan_adapter import MockVNyanAdapter
from autolive.execution.mc_executor import MCExecutor


class TestVNyanAdapters(unittest.IsolatedAsyncioTestCase):

    async def test_vnyan_adapter_and_mc_executor(self):
        vnyan = MockVNyanAdapter()
        await vnyan.connect()
        self.assertTrue(vnyan.is_connected)

        executor = MCExecutor(vnyan, default_duration_s=0.02)
        completed_actions = []
        executor.set_completion_callback(lambda act_id, dom: completed_actions.append(act_id))

        action = ActionRequest.create(
            "CELEBRATE",
            ActionDomain.MC,
            AudioPriority.MAJOR_GIFT,
            {"expression": "HAPPY", "duration_s": 0.02},
        )

        await executor.execute(action)
        self.assertIn("CELEBRATE", vnyan.triggered_actions)
        self.assertEqual(vnyan.current_expression, "HAPPY")

        await asyncio.sleep(0.10)
        self.assertIn(action.action_id, completed_actions)

        await vnyan.disconnect()
        self.assertFalse(vnyan.is_connected)


if __name__ == "__main__":
    unittest.main()
