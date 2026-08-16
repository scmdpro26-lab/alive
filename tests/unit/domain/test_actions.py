"""
Unit tests for Domain Actions, Lifecycle transitions, TTL, Preconditions, and Decisions.
"""

import time
import unittest
from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import (
    ActionRequest,
    ActionOwnership,
    InterruptPolicy,
    ResumePolicy,
)
from autolive.domain.actions.action_decision import ActionDecision
from autolive.domain.actions.preconditions import (
    ProductPrecondition,
    StockPrecondition,
    CompositePrecondition,
)
from autolive.domain.state.show_state import ShowState, ProductSlice


class TestDomainActions(unittest.TestCase):

    def test_action_request_creation(self):
        action = ActionRequest.create(
            action_type="TTS_INTERACTIVE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Dạ áo size L còn hàng ạ"},
            ttl_seconds=10.0,
        )
        self.assertEqual(action.action_type, "TTS_INTERACTIVE")
        self.assertEqual(action.domain, ActionDomain.AUDIO)
        self.assertEqual(action.priority, 3)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.CREATED)
        self.assertFalse(action.is_expired)

    def test_action_ttl_expiration(self):
        action = ActionRequest.create(
            action_type="LIKE_POP",
            domain=ActionDomain.UI,
            priority=AudioPriority.LIKE_EFFECT,
            payload={"likes": 1},
            ttl_seconds=0.01,  # 10ms
        )
        time.sleep(0.02)
        self.assertTrue(action.is_expired)

    def test_priority_bypass_constraint(self):
        # Invalid bypass attempt must raise ValueError
        with self.assertRaises(ValueError):
            ActionRequest.create(
                action_type="TTS_INTERACTIVE",
                domain=ActionDomain.AUDIO,
                priority=AudioPriority.TTS_INTERACTIVE,
                payload={},
                priority_bypass=True,  # Forbidden for TTS
            )

        # Valid bypass attempt for EMERGENCY_STOP must succeed
        em_action = ActionRequest.create(
            action_type="EMERGENCY_STOP",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={},
            priority_bypass=True,
        )
        self.assertTrue(em_action.priority_bypass)

    def test_lifecycle_transitions(self):
        action = ActionRequest.create(
            action_type="TTS_INTERACTIVE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={},
        )
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.CREATED)

        action.transition_to(ActionLifecycleState.REQUESTED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.REQUESTED)

        action.transition_to(ActionLifecycleState.EXECUTING)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.EXECUTING)

        action.transition_to(ActionLifecycleState.INTERRUPTED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.INTERRUPTED)

        action.transition_to(ActionLifecycleState.RESUMED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.RESUMED)

        action.transition_to(ActionLifecycleState.EXECUTING)
        action.transition_to(ActionLifecycleState.COMPLETED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.COMPLETED)

        # Transitioning out of COMPLETED terminal state must fail
        with self.assertRaises(ValueError):
            action.transition_to(ActionLifecycleState.REQUESTED)

    def test_precondition_evaluation(self):
        state = ShowState().with_product_update(
            product_id="SKU001",
            name="Áo Polo",
            price=299000.0,
            stock=15,
        )

        cond1 = ProductPrecondition(expected_product_id="SKU001")
        cond2 = StockPrecondition(min_stock=5)
        composite = CompositePrecondition(conditions=[cond1, cond2])

        self.assertTrue(composite.evaluate(state))

        # Stale state: stock drops below requirement
        low_stock_state = state.with_product_update(
            product_id="SKU001",
            name="Áo Polo",
            price=299000.0,
            stock=2,
        )
        self.assertFalse(composite.evaluate(low_stock_state))
        self.assertIn("Stock insufficient", composite.get_failure_reason(low_stock_state))

        # Stale state: product switched
        switched_state = state.with_product_update(
            product_id="SKU002",
            name="Quần Jeans",
            price=399000.0,
            stock=20,
        )
        self.assertFalse(composite.evaluate(switched_state))
        self.assertIn("Product mismatch", composite.get_failure_reason(switched_state))

    def test_action_decisions(self):
        d1 = ActionDecision.execute_now("act_1", "Admitted")
        self.assertEqual(d1.verdict, ActionVerdict.EXECUTE_NOW)

        d2 = ActionDecision.interrupt_and_execute("act_2", "act_1", "Preempt")
        self.assertEqual(d2.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(d2.interrupted_action_id, "act_1")

        d3 = ActionDecision.cancelled("act_3", "Precondition failed")
        self.assertEqual(d3.verdict, ActionVerdict.CANCELLED)


if __name__ == "__main__":
    unittest.main()
