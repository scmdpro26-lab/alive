"""
Unit tests for SCMD Auto Live v4.0 CommercePlatformPort & SimulatedCommerceAdapter.
"""

import unittest
from autolive.domain.models.enums import HighlightCapability
from autolive.ports.commerce_port import (
    CommercePlatformPort,
    HighlightResult,
    ViewerCommentEvent,
    OrderWebhookPayload,
)
from autolive.adapters.simulated_adapter import SimulatedCommerceAdapter


class TestCommercePortAndSimulationSprint4(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = SimulatedCommerceAdapter()
        await self.adapter.start_event_listener()

    async def asyncTearDown(self):
        await self.adapter.stop_event_listener()

    async def test_fetch_catalog_and_inventory(self):
        """Simulator provides 10 catalog products with stock verification."""
        catalog = await self.adapter.fetch_catalog()
        self.assertEqual(len(catalog), 10)

        stock_m = await self.adapter.sync_inventory("PROD_01", "SKU_PROD_01_M")
        self.assertEqual(stock_m, 20)

    async def test_product_highlight_capability_resolution(self):
        """Highlighting resolves capability explicitly (UNSUPPORTED -> SCMD Overlay fallback)."""
        res = await self.adapter.request_product_highlight("PROD_01")
        self.assertEqual(res.capability, HighlightCapability.UNSUPPORTED)
        self.assertTrue(res.is_pinned)
        self.assertEqual(res.product_id, "PROD_01")
        self.assertIn("Overlay Pinning activated", res.message)

        # Invalid product highlights as FAILED
        res_err = await self.adapter.request_product_highlight("PROD_NON_EXISTENT")
        self.assertEqual(res_err.capability, HighlightCapability.FAILED)
        self.assertFalse(res_err.is_pinned)

    async def test_simulated_comment_and_order_flow(self):
        """Simulate buyer chat and confirmed paid order."""
        cmt = self.adapter.simulate_incoming_comment("Nguyễn Văn A", "Áo này có size L không shop?")
        self.assertEqual(cmt.nickname, "Nguyễn Văn A")
        self.assertIn("size L", cmt.message)

        # Place order -> decrements stock and creates PAID order
        order = self.adapter.simulate_order_placement("PROD_01", "SKU_PROD_01_M", "Nguyễn Văn A")
        self.assertEqual(order.status, "PAID")
        self.assertEqual(order.product_id, "PROD_01")
        self.assertTrue(order.signature_verified)

        # Check stock decremented
        stock_after = await self.adapter.sync_inventory("PROD_01", "SKU_PROD_01_M")
        self.assertEqual(stock_after, 19)

        # Reconcile orders
        recent = await self.adapter.fetch_recent_orders(0.0)
        self.assertEqual(len(recent), 1)
        self.assertEqual(recent[0].order_id, order.order_id)


if __name__ == "__main__":
    unittest.main()
