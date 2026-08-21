"""
Unit tests for MCSpeechGovernor and CommentBurstAggregator.
"""

import time
import unittest

from autolive.brain.policy.speech_governor import MCSpeechGovernor, CommentBurstAggregator
from autolive.brain.intent.intent_types import IntentType


class TestMCSpeechGovernor(unittest.TestCase):
    """Test pacing, cooldowns, consecutive limits, and high-priority bypass in MCSpeechGovernor."""

    def setUp(self):
        self.governor = MCSpeechGovernor(
            min_interval_s=6.0,
            max_speech_duration_s=12.0,
            cooldown_after_speech_s=4.0,
            max_consecutive_responses=2,
            burst_cooldown_s=8.0,
        )

    def test_initial_state_allows_speech(self):
        """On cold start, both interactive Q&A and timeline narration are allowed."""
        can_speak, reason = self.governor.can_mc_speak("PRICE_QUERY", now=100.0)
        self.assertTrue(can_speak)

        can_speak_bg, reason_bg = self.governor.can_mc_speak("TIMELINE_NARRATION", now=100.0)
        self.assertTrue(can_speak_bg)

    def test_high_priority_commercial_events_bypass_cooldowns(self):
        """ORDER_CELEBRATION and MAJOR_GIFT_REACTION always bypass any cooldown or burst limit."""
        # Force burst cooldown state
        now = 100.0
        self.governor.record_speech_started("Spoken 1", duration_s=3.0, now=now)
        self.governor.record_speech_started("Spoken 2", duration_s=3.0, now=now + 4.0)
        self.governor.record_speech_finished(now=now + 7.0)

        # In burst cooldown for regular queries at t = 108.0
        can_speak_qa, _ = self.governor.can_mc_speak("PRICE_QUERY", now=now + 8.0)
        self.assertFalse(can_speak_qa)

        # But ORDER_CELEBRATION and MAJOR_GIFT_REACTION pass immediately!
        can_order, _ = self.governor.can_mc_speak("ORDER_CELEBRATION", now=now + 8.0)
        self.assertTrue(can_order)

        can_gift, _ = self.governor.can_mc_speak("MAJOR_GIFT_REACTION", now=now + 8.0)
        self.assertTrue(can_gift)

        can_pin, _ = self.governor.can_mc_speak("PRODUCT_PIN_SYNC", now=now + 8.0)
        self.assertTrue(can_pin)

    def test_min_interval_and_post_speech_cooldown_for_timeline(self):
        """Timeline narration is suppressed until min_interval and post-speech cooldown have passed."""
        now = 100.0
        self.governor.record_speech_started("Intro", duration_s=3.0, now=now)
        self.governor.record_speech_finished(now=now + 3.0)

        # At t = 104.0 (1s after finish): within post-speech cooldown (4.0s) -> Rejected
        can_speak, reason = self.governor.can_mc_speak("TIMELINE_NARRATION", now=now + 4.0)
        self.assertFalse(can_speak)
        self.assertIn("post-speech cooldown", reason)

        # At t = 105.0 (2s after finish): still in post-speech cooldown -> Rejected
        can_speak, _ = self.governor.can_mc_speak("TIMELINE_NARRATION", now=now + 5.0)
        self.assertFalse(can_speak)

        # At t = 107.5 (4.5s after finish, 7.5s after start): cooldown passed & min_interval (6.0s) passed -> Granted
        can_speak, _ = self.governor.can_mc_speak("TIMELINE_NARRATION", now=now + 7.5)
        self.assertTrue(can_speak)

    def test_max_consecutive_responses_triggers_burst_cooldown(self):
        """After 2 consecutive responses, MC enters 8s burst cooldown for interactive Q&A."""
        now = 100.0
        # 1st response
        self.governor.record_speech_started("Reply 1", duration_s=2.0, now=now)
        self.governor.record_speech_finished(now=now + 2.0)
        self.assertEqual(self.governor.consecutive_responses, 1)

        # 2nd response immediately
        can_speak_2, _ = self.governor.can_mc_speak("PRICE_QUERY", now=now + 2.5)
        self.assertTrue(can_speak_2)
        self.governor.record_speech_started("Reply 2", duration_s=2.0, now=now + 2.5)
        self.governor.record_speech_finished(now=now + 4.5)
        self.assertEqual(self.governor.consecutive_responses, 2)

        # 3rd response within burst cooldown (t = 106.0, only 1.5s after finish, burst_cooldown is 8.0s) -> Rejected
        can_speak_3, reason_3 = self.governor.can_mc_speak("STOCK_QUERY", now=now + 6.0)
        self.assertFalse(can_speak_3)
        self.assertIn("burst cooldown", reason_3)

        # After burst cooldown expires (t = 113.0, 8.5s after finish) -> Granted and consecutive count resets
        can_speak_after, _ = self.governor.can_mc_speak("STOCK_QUERY", now=now + 13.0)
        self.assertTrue(can_speak_after)

    def test_reset_governor(self):
        """Reset clears all cooldown states and consecutive counts."""
        now = 100.0
        self.governor.record_speech_started("Test", duration_s=3.0, now=now)
        self.governor.record_speech_started("Test 2", duration_s=3.0, now=now + 1.0)
        self.assertEqual(self.governor.consecutive_responses, 2)

        self.governor.reset()
        self.assertEqual(self.governor.consecutive_responses, 0)
        can_speak, _ = self.governor.can_mc_speak("TIMELINE_NARRATION", now=now + 1.5)
        self.assertTrue(can_speak)


class TestCommentBurstAggregator(unittest.TestCase):
    """Test comment collection, topic classification, and burst deduplication in CommentBurstAggregator."""

    def setUp(self):
        self.aggregator = CommentBurstAggregator(burst_window_s=2.0)

    def test_empty_flush_returns_empty(self):
        """Flushing empty buffer returns empty list."""
        self.assertEqual(self.aggregator.flush_pending(now=100.0), [])

    def test_single_comment_no_burst(self):
        """Single comment is returned as non-burst item."""
        self.aggregator.add_comment("Nam", "Giá bao nhiêu vậy shop?", now=100.0)
        results = self.aggregator.flush_pending(now=101.0)

        self.assertEqual(len(results), 1)
        self.assertFalse(results[0]["is_burst"])
        self.assertEqual(results[0]["topic"], "PRICE")
        self.assertEqual(results[0]["count"], 1)
        self.assertEqual(results[0]["users"], ["Nam"])

    def test_twenty_duplicate_size_l_comments_aggregated_into_one(self):
        """20 comments asking about size L within 2 seconds are aggregated into 1 single response."""
        now = 100.0
        for i in range(20):
            self.aggregator.add_comment(f"User_{i}", f"Shop ơi còn size L không ạ?", now=now + (i * 0.05))

        results = self.aggregator.flush_pending(now=now + 1.5)
        self.assertEqual(len(results), 1)

        burst_res = results[0]
        self.assertTrue(burst_res["is_burst"])
        self.assertEqual(burst_res["topic"], "SIZE_L")
        self.assertEqual(burst_res["count"], 20)
        self.assertEqual(len(burst_res["users"]), 20)
        self.assertIn("size L", burst_res["aggregated_text"])
        self.assertIn("vẫn còn sẵn hàng", burst_res["aggregated_text"])

    def test_multiple_distinct_topics_in_burst(self):
        """Different topics in the same window are grouped separately."""
        now = 100.0
        # 5 asking about price
        for i in range(5):
            self.aggregator.add_comment(f"Price_User_{i}", "Bao nhiêu tiền một áo?", now=now)
        # 3 asking about material
        for i in range(3):
            self.aggregator.add_comment(f"Mat_User_{i}", "Chất vải có co giãn không shop?", now=now)
        # 1 greeting
        self.aggregator.add_comment("Greet_User", "Chào shop nha", now=now)

        results = self.aggregator.flush_pending(now=now + 1.0)
        self.assertEqual(len(results), 3)

        topic_map = {r["topic"]: r for r in results}
        self.assertIn("PRICE", topic_map)
        self.assertIn("MATERIAL", topic_map)
        self.assertIn("GREETING", topic_map)

        self.assertEqual(topic_map["PRICE"]["count"], 5)
        self.assertTrue(topic_map["PRICE"]["is_burst"])
        self.assertIn("giá cực ưu đãi", topic_map["PRICE"]["aggregated_text"])

        self.assertEqual(topic_map["MATERIAL"]["count"], 3)
        self.assertTrue(topic_map["MATERIAL"]["is_burst"])

        self.assertEqual(topic_map["GREETING"]["count"], 1)
        self.assertFalse(topic_map["GREETING"]["is_burst"])


if __name__ == "__main__":
    unittest.main()
