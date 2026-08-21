"""
Unit tests for Invariant A6: Strict Runtime Enforcement of priority_bypass.
Verifies that only EMERGENCY_STOP and OPERATOR_MANUAL_OVERRIDE may assert priority_bypass at runtime.
"""

import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority, ActionVerdict
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.director import LiveDirector


class TestPriorityBypassGuard(unittest.TestCase):

    def setUp(self):
        self.director = LiveDirector()

    def test_priority_bypass_rejected_for_unauthorized_action_types(self):
        """Test that passing priority_bypass=True for TTS/interactive actions is rejected at runtime."""
        unauthorized_types = [
            "TTS_PRICE_ANSWER",
            "TIMELINE_SEGMENT_SCRIPT",
            "LIKE_EFFECT",
            "SOCIAL_CHIME",
            "FLASH_SALE_TRIGGER",
        ]

        for act_type in unauthorized_types:
            act = ActionRequest(
                action_id=f"act_unauth_{act_type}",
                action_type=act_type,
                domain=ActionDomain.AUDIO,
                priority=AudioPriority.TTS_INTERACTIVE,
                payload={"text": "Test bypass"},
            )
            decision = self.director.request_action(act, priority_bypass=True)
            self.assertEqual(decision.verdict, ActionVerdict.REJECTED)
            self.assertIn("Security Violation", decision.reason)
            self.assertIn("Invariant A6", decision.reason)

    def test_priority_bypass_allowed_for_operator_manual_override(self):
        """Test that priority_bypass=True is permitted for OPERATOR_MANUAL_OVERRIDE."""
        override_action = ActionRequest(
            action_id="act_operator_01",
            action_type="OPERATOR_MANUAL_OVERRIDE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"text": "Giảm giá đặc biệt do MC can thiệp", "operator_id": "op_admin"},
        )
        decision = self.director.request_action(override_action, priority_bypass=True)
        self.assertEqual(decision.verdict, ActionVerdict.EXECUTE_NOW)
        self.assertTrue(override_action.priority_bypass)

    def test_priority_bypass_allowed_for_emergency_stop(self):
        """Test that priority_bypass=True is permitted for EMERGENCY_STOP."""
        em_action = ActionRequest(
            action_id="act_emergency_01",
            action_type="EMERGENCY_STOP",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"reason": "Manual operator stop"},
        )
        decision = self.director.request_action(em_action, priority_bypass=True)
        self.assertEqual(decision.verdict, ActionVerdict.EXECUTE_NOW)
        self.assertTrue(em_action.priority_bypass)


if __name__ == "__main__":
    unittest.main()
