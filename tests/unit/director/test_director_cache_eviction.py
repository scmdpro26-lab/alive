"""
Unit tests for LiveDirector Bounded Cache & Anti-Leak Eviction.
Verifies TTL-based pruning, max_cache_size FIFO eviction, and constant bounded memory under continuous operations.
"""

import time
import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.director import LiveDirector


class TestDirectorCacheEviction(unittest.TestCase):

    def test_decisions_cache_max_capacity_bounded(self):
        """Test that _decisions_cache strictly never exceeds max_cache_size."""
        max_size = 50
        director = LiveDirector(cache_ttl_s=3600.0, max_cache_size=max_size)

        # Generate 200 actions
        for i in range(200):
            act = ActionRequest(
                action_id=f"act_load_{i:04d}",
                action_type="TEST_ACTION",
                domain=ActionDomain.AUDIO,
                priority=AudioPriority.TTS_TIMELINE,
                payload={"index": i},
                ttl_seconds=10.0,
            )
            director.request_action(act)
            director.notify_action_complete(act.action_id, ActionDomain.AUDIO)

        # Cache sizes must be strictly bounded <= max_size
        self.assertLessEqual(len(director._decisions_cache), max_size)
        self.assertLessEqual(len(director._completed_actions), max_size)

    def test_decisions_cache_ttl_eviction(self):
        """Test that entries older than cache_ttl_s are pruned on subsequent operations."""
        ttl = 0.05  # 50ms TTL for test
        director = LiveDirector(cache_ttl_s=ttl, max_cache_size=100)

        act1 = ActionRequest(
            action_id="act_ttl_01",
            action_type="TEST_ACTION",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_TIMELINE,
            payload={"test": 1},
        )
        director.request_action(act1)
        director.notify_action_complete(act1.action_id, ActionDomain.AUDIO)

        self.assertIn("act_ttl_01", director._decisions_cache)
        self.assertIn("act_ttl_01", director._completed_actions)

        # Sleep past TTL
        time.sleep(0.06)

        # New action triggers pruning
        act2 = ActionRequest(
            action_id="act_ttl_02",
            action_type="TEST_ACTION",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_TIMELINE,
            payload={"test": 2},
        )
        director.request_action(act2)

        # act1 should now be evicted
        self.assertNotIn("act_ttl_01", director._decisions_cache)
        self.assertNotIn("act_ttl_01", director._completed_actions)
        self.assertIn("act_ttl_02", director._decisions_cache)

    def test_idempotency_within_cache_window(self):
        """Test that duplicate request_action calls return identical cached decisions while alive."""
        director = LiveDirector(cache_ttl_s=60.0, max_cache_size=100)
        act = ActionRequest(
            action_id="act_idem_01",
            action_type="TEST_ACTION",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"test": 3},
        )

        dec1 = director.request_action(act)
        dec2 = director.request_action(act)
        self.assertEqual(dec1.verdict, dec2.verdict)
        self.assertEqual(dec1.action_id, dec2.action_id)


if __name__ == "__main__":
    unittest.main()
