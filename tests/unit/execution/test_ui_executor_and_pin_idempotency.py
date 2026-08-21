"""
Unit tests for UIExecutor and ProductPinFSM idempotency.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.models.enums import ProductPinState
from autolive.domain.state_machine.pin_fsm import ProductPinFSM
from autolive.execution.ui_executor import UIExecutor


class TestUIExecutorAndPinIdempotency(unittest.IsolatedAsyncioTestCase):

    async def test_ui_executor_executes_and_completes_action(self):
        broadcasted = []
        completed = []

        async def mock_broadcast(action_type, payload):
            broadcasted.append((action_type, payload))

        executor = UIExecutor(broadcast_callback=mock_broadcast)
        executor.set_completion_callback(lambda act_id, domain: completed.append((act_id, domain)))
        self.assertEqual(executor.domain, ActionDomain.UI)

        action = ActionRequest.create(
            "LIKE_BURST",
            ActionDomain.UI,
            AudioPriority.LIKE_EFFECT,
            {"like_count": 50, "duration_s": 0.01},
        )
        action.transition_to(ActionLifecycleState.REQUESTED)
        action.transition_to(ActionLifecycleState.EXECUTING)

        res = await executor.execute(action)
        self.assertTrue(res)
        self.assertEqual(len(broadcasted), 1)
        self.assertEqual(broadcasted[0][0], "LIKE_BURST")
        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0], (action.action_id, ActionDomain.UI))
        self.assertFalse(executor.is_busy)

    def test_pin_fsm_idempotency(self):
        """PINNED -> PINNED must be valid and idempotent."""
        self.assertTrue(ProductPinFSM.can_transition(ProductPinState.PINNED, ProductPinState.PINNED))
        res = ProductPinFSM.transition(ProductPinState.PINNED, ProductPinState.PINNED)
        self.assertEqual(res, ProductPinState.PINNED)

        """UNPINNED -> UNPINNED must be valid and idempotent."""
        self.assertTrue(ProductPinFSM.can_transition(ProductPinState.UNPINNED, ProductPinState.UNPINNED))
        res2 = ProductPinFSM.transition(ProductPinState.UNPINNED, ProductPinState.UNPINNED)
        self.assertEqual(res2, ProductPinState.UNPINNED)
