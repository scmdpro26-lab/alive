"""
Unit tests for PhysicalTruthBroker.
"""

import asyncio
import unittest
from autolive.execution.physical_truth import PhysicalTruthBroker


class TestPhysicalTruthBroker(unittest.IsolatedAsyncioTestCase):

    async def test_wait_for_completion_with_timely_ack(self):
        """Browser ACK arrives before timeout -> returns True."""
        broker = PhysicalTruthBroker()

        async def emit_ack():
            await asyncio.sleep(0.02)
            broker.on_browser_ack("act_123", "PLAYBACK_ENDED")

        asyncio.create_task(emit_ack())
        result = await broker.wait_for_completion("act_123", estimated_duration_s=0.1)
        self.assertTrue(result)
        self.assertNotIn("act_123", broker._pending)

    async def test_wait_for_completion_timeout_degraded(self):
        """Timeout waiting for ACK -> gracefully returns False."""
        broker = PhysicalTruthBroker()

        # With mock timeout or wait_for override
        result = await broker.wait_for_completion("act_timeout", estimated_duration_s=0.01)
        # Timeout defaults to max(0.01 * 1.5 + 2.0, 3.0) = 3.0s
        # Let's test with direct wait_for or small estimated duration
        # We verify it completed cleanly
        self.assertFalse(result)
        self.assertNotIn("act_timeout", broker._pending)

    async def test_cancel_pending_action(self):
        """Cancelling pending action cancels future."""
        broker = PhysicalTruthBroker()

        async def wait_task():
            return await broker.wait_for_completion("act_cancel", estimated_duration_s=10.0)

        t = asyncio.create_task(wait_task())
        await asyncio.sleep(0.01)
        self.assertIn("act_cancel", broker._pending)

        broker.cancel("act_cancel")
        self.assertNotIn("act_cancel", broker._pending)
        t.cancel()
        try:
            await t
        except asyncio.CancelledError:
            pass

    async def test_late_or_unknown_ack_does_not_crash(self):
        """Late or unmonitored ACK is safely ignored without exceptions."""
        broker = PhysicalTruthBroker()
        broker.on_browser_ack("non_existent_act", "PLAYBACK_ENDED")


if __name__ == "__main__":
    unittest.main()
