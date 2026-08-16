"""
Unit tests for LiveDirector Arbitration and Golden Scenarios.
GS-01, GS-02, GS-04, GS-05, GS-06, GS-10, GS-13, GS-14.
"""

import time
import unittest

from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.preconditions import ProductPrecondition
from autolive.domain.state.show_state import ShowState
from autolive.director.director import LiveDirector


class TestDirectorArbitration(unittest.TestCase):

    def setUp(self):
        self.director = LiveDirector()

    def test_gs01_order_interrupts_tts_and_resumes(self):
        """
        GS-01: Order Interrupts TTS.
        1. TTS (P3) arrives -> EXECUTE_NOW.
        2. ORDER (P1) arrives -> INTERRUPT_AND_EXECUTE (TTS moved to resume queue).
        3. ORDER completes -> notify_action_complete returns TTS resumed.
        4. TTS completes -> Actuator is free.
        """
        tts_action = ActionRequest.create(
            "TTS_INTERACTIVE",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"text": "Dạ em chào anh Nam..."},
        )
        dec1 = self.director.request_action(tts_action)
        self.assertEqual(dec1.verdict, ActionVerdict.EXECUTE_NOW)
        self.assertEqual(tts_action.lifecycle_state, ActionLifecycleState.EXECUTING)

        # Order arrives while TTS is executing
        order_action = ActionRequest.create(
            "SFX_ORDER",
            ActionDomain.AUDIO,
            AudioPriority.CRITICAL_ORDER,
            {"order_id": "ord_001"},
        )
        dec2 = self.director.request_action(order_action)
        self.assertEqual(dec2.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(dec2.interrupted_action_id, tts_action.action_id)
        self.assertEqual(tts_action.lifecycle_state, ActionLifecycleState.INTERRUPTED)
        self.assertEqual(order_action.lifecycle_state, ActionLifecycleState.EXECUTING)
        self.assertEqual(self.director.get_queue_size(ActionDomain.AUDIO), 1)

        # Order completes
        resumed = self.director.notify_action_complete(order_action.action_id, ActionDomain.AUDIO)
        self.assertIsNotNone(resumed)
        self.assertEqual(resumed.action_id, tts_action.action_id)
        self.assertEqual(tts_action.lifecycle_state, ActionLifecycleState.EXECUTING)
        self.assertEqual(self.director.get_queue_size(ActionDomain.AUDIO), 0)

        # TTS finishes
        resumed_none = self.director.notify_action_complete(tts_action.action_id, ActionDomain.AUDIO)
        self.assertIsNone(resumed_none)
        self.assertNotIn("AUDIO", self.director.get_active_owners())

    def test_gs02_gift_interrupts_timeline(self):
        """
        GS-02: Gift Interrupts Timeline.
        Timeline (P4) running -> Gift (P2) arrives -> Timeline paused -> Gift completes -> Timeline resumed.
        """
        timeline = ActionRequest.create("TIMELINE_TTS", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {})
        gift = ActionRequest.create("GIFT_EFFECT", ActionDomain.AUDIO, AudioPriority.MAJOR_GIFT, {})

        dec1 = self.director.request_action(timeline)
        self.assertEqual(dec1.verdict, ActionVerdict.EXECUTE_NOW)

        dec2 = self.director.request_action(gift)
        self.assertEqual(dec2.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(timeline.lifecycle_state, ActionLifecycleState.INTERRUPTED)

        resumed = self.director.notify_action_complete(gift.action_id, ActionDomain.AUDIO)
        self.assertEqual(resumed.action_id, timeline.action_id)
        self.assertEqual(timeline.lifecycle_state, ActionLifecycleState.EXECUTING)

    def test_gs04_stale_action_with_precondition_on_request(self):
        """
        GS-04: Stale action rejected due to precondition failure.
        """
        state = ShowState().with_product_update(
            product_id="SKU_SHIRT",
            name="Áo Sơ Mi",
            price=199000.0,
            stock=10,
        )
        action_for_jean = ActionRequest.create(
            "JEAN_QA",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {},
            preconditions=[ProductPrecondition(expected_product_id="SKU_JEAN")],
        )

        dec = self.director.request_action(action_for_jean, state=state)
        self.assertEqual(dec.verdict, ActionVerdict.CANCELLED)
        self.assertEqual(action_for_jean.lifecycle_state, ActionLifecycleState.CANCELLED)

    def test_gs05_mc_actuator_single_ownership(self):
        """
        GS-05: MC Actuator Single Ownership.
        POINT_RIGHT running (P4) -> GREETING (P4) arrives (equal priority) -> GREETING queued -> POINT completes -> GREETING executed.
        """
        act_point = ActionRequest.create("POINT_RIGHT", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {})
        act_greeting = ActionRequest.create("GREETING", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {})

        dec1 = self.director.request_action(act_point)
        self.assertEqual(dec1.verdict, ActionVerdict.EXECUTE_NOW)

        dec2 = self.director.request_action(act_greeting)
        self.assertEqual(dec2.verdict, ActionVerdict.QUEUED)
        self.assertEqual(self.director.get_queue_size(ActionDomain.MC), 1)

        resumed = self.director.notify_action_complete(act_point.action_id, ActionDomain.MC)
        self.assertEqual(resumed.action_id, act_greeting.action_id)
        self.assertEqual(act_greeting.lifecycle_state, ActionLifecycleState.EXECUTING)

    def test_gs06_action_ttl_expiration_on_request(self):
        """
        GS-06: Action with expired TTL rejected on request.
        """
        action = ActionRequest.create(
            "LIKE_POP",
            ActionDomain.UI,
            AudioPriority.LIKE_EFFECT,
            {},
            ttl_seconds=0.01,
        )
        time.sleep(0.02)
        dec = self.director.request_action(action)
        self.assertEqual(dec.verdict, ActionVerdict.EXPIRED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.EXPIRED)

    def test_gs10_emergency_stop(self):
        """
        GS-10: Emergency Stop cancels all active and queued actions across domains.
        """
        act_audio = ActionRequest.create("AUDIO_SPEAK", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {})
        act_mc = ActionRequest.create("MC_ANIM", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {})
        act_queued = ActionRequest.create("AUDIO_QUEUED", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {})

        self.director.request_action(act_audio)
        self.director.request_action(act_mc)
        self.director.request_action(act_queued)  # Queued on AUDIO

        self.assertEqual(len(self.director.get_active_owners()), 2)
        self.assertEqual(self.director.get_queue_size(ActionDomain.AUDIO), 1)

        cancelled_ids = self.director.emergency_stop()
        self.assertIn(act_audio.action_id, cancelled_ids)
        self.assertIn(act_mc.action_id, cancelled_ids)
        self.assertIn(act_queued.action_id, cancelled_ids)

        self.assertEqual(len(self.director.get_active_owners()), 0)
        self.assertEqual(self.director.get_queue_size(ActionDomain.AUDIO), 0)

    def test_gs13_idempotent_completion_notification(self):
        """
        GS-13: Idempotent Completion Notification.
        Calling notify_action_complete twice for the same action_id is safe and returns None on duplicate call.
        """
        act = ActionRequest.create("TTS_01", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        self.director.request_action(act)

        first_complete = self.director.notify_action_complete(act.action_id, ActionDomain.AUDIO)
        self.assertIsNone(first_complete)  # No queued items

        # Duplicate complete call
        second_complete = self.director.notify_action_complete(act.action_id, ActionDomain.AUDIO)
        self.assertIsNone(second_complete)  # Safe no-op

    def test_gs14_multi_actuator_independent_arbitration(self):
        """
        GS-14: Multi-Actuator Independent Arbitration.
        MC executing POINT_RIGHT (P4) and Audio executing TTS_Q&A (P3).
        Order (P1) arrives on AUDIO -> Audio is interrupted, but MC continues executing undisturbed.
        """
        mc_point = ActionRequest.create("POINT_RIGHT", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {})
        audio_qa = ActionRequest.create("TTS_Q&A", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})

        self.director.request_action(mc_point)
        self.director.request_action(audio_qa)

        self.assertEqual(mc_point.lifecycle_state, ActionLifecycleState.EXECUTING)
        self.assertEqual(audio_qa.lifecycle_state, ActionLifecycleState.EXECUTING)

        # Order arrives targeting AUDIO domain
        order_sfx = ActionRequest.create("ORDER_SFX", ActionDomain.AUDIO, AudioPriority.CRITICAL_ORDER, {})
        dec = self.director.request_action(order_sfx)

        self.assertEqual(dec.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(audio_qa.lifecycle_state, ActionLifecycleState.INTERRUPTED)
        # MC actuator remains EXECUTING!
        self.assertEqual(mc_point.lifecycle_state, ActionLifecycleState.EXECUTING)
        self.assertEqual(self.director.get_active_owners()["MC"], mc_point.action_id)
        self.assertEqual(self.director.get_active_owners()["AUDIO"], order_sfx.action_id)


if __name__ == "__main__":
    unittest.main()
