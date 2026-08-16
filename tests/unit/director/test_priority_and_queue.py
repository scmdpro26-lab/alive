"""
Unit tests for PriorityEvaluator and PriorityResumeQueue (GS-11, GS-12).
"""

import time
import unittest

from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.preconditions import ProductPrecondition
from autolive.domain.state.show_state import ShowState
from autolive.director.priority import PriorityEvaluator
from autolive.director.resume_queue import PriorityResumeQueue


class TestPriorityAndQueue(unittest.TestCase):

    def test_priority_evaluator(self):
        self.assertTrue(
            PriorityEvaluator.is_higher_priority(
                AudioPriority.CRITICAL_ORDER, AudioPriority.TTS_INTERACTIVE
            )
        )
        self.assertFalse(
            PriorityEvaluator.is_higher_priority(
                AudioPriority.TTS_TIMELINE, AudioPriority.MAJOR_GIFT
            )
        )

        p1_act = ActionRequest.create("ORDER", ActionDomain.AUDIO, AudioPriority.CRITICAL_ORDER, {})
        p3_act = ActionRequest.create("TTS", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        p3_uninterruptible = ActionRequest.create(
            "TTS_LOCKED", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {}
        )
        p3_uninterruptible.interruptible = False

        self.assertTrue(PriorityEvaluator.can_preempt(p1_act, p3_act))
        self.assertFalse(PriorityEvaluator.can_preempt(p1_act, p3_uninterruptible))

    def test_resume_queue_priority_ordering(self):
        queue = PriorityResumeQueue()

        act_p4 = ActionRequest.create("TIMELINE", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {})
        act_p3 = ActionRequest.create("Q&A", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        act_p2 = ActionRequest.create("GIFT", ActionDomain.AUDIO, AudioPriority.MAJOR_GIFT, {})

        # Push in reverse order
        queue.push(act_p4)
        queue.push(act_p3)
        queue.push(act_p2)

        # Pop should yield in priority order: P2 -> P3 -> P4
        popped1 = queue.pop_valid()
        popped2 = queue.pop_valid()
        popped3 = queue.pop_valid()

        self.assertEqual(popped1.action_id, act_p2.action_id)
        self.assertEqual(popped2.action_id, act_p3.action_id)
        self.assertEqual(popped3.action_id, act_p4.action_id)
        self.assertTrue(queue.is_empty())

    def test_gs11_resume_queue_ttl_expiration(self):
        """
        GS-11: Action Expiration in Resume Queue.
        Action with 20ms TTL pushed to queue. After 30ms, popping should discard it as EXPIRED.
        """
        queue = PriorityResumeQueue()
        act_short_ttl = ActionRequest.create(
            "QUICK_REACTION",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {},
            ttl_seconds=0.02,  # 20ms TTL
        )
        act_valid = ActionRequest.create(
            "VALID_TTS",
            ActionDomain.AUDIO,
            AudioPriority.TTS_TIMELINE,
            {},
            ttl_seconds=60.0,
        )

        queue.push(act_short_ttl)
        queue.push(act_valid)

        time.sleep(0.03)  # Wait for short TTL to expire

        # pop_valid should discard short_ttl as EXPIRED and return act_valid
        popped = queue.pop_valid()
        self.assertIsNotNone(popped)
        self.assertEqual(popped.action_id, act_valid.action_id)
        self.assertEqual(act_short_ttl.lifecycle_state, ActionLifecycleState.EXPIRED)

    def test_gs12_resume_queue_precondition_invalidation(self):
        """
        GS-12: Precondition Invalidation on Resume.
        Action Q&A about Product A paused. When state changes to Product B, popping should discard as CANCELLED.
        """
        queue = PriorityResumeQueue()

        state_prod_a = ShowState().with_product_update(
            product_id="SKU_A",
            name="Áo Polo",
            price=200000.0,
            stock=10,
        )
        state_prod_b = ShowState().with_product_update(
            product_id="SKU_B",
            name="Quần Jean",
            price=350000.0,
            stock=10,
        )

        act_prod_a = ActionRequest.create(
            "Q&A_PROD_A",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {},
            preconditions=[ProductPrecondition(expected_product_id="SKU_A")],
        )
        act_general = ActionRequest.create(
            "GENERAL_TIMELINE",
            ActionDomain.AUDIO,
            AudioPriority.TTS_TIMELINE,
            {},
        )

        queue.push(act_prod_a)
        queue.push(act_general)

        # Pop under state_prod_b (Product changed during pause)
        popped = queue.pop_valid(state=state_prod_b)
        self.assertIsNotNone(popped)
        self.assertEqual(popped.action_id, act_general.action_id)
        self.assertEqual(act_prod_a.lifecycle_state, ActionLifecycleState.CANCELLED)


if __name__ == "__main__":
    unittest.main()
