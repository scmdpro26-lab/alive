"""
Unit tests for TikTok Shop Showcase & Live Studio Synchronization.
Verifies 1-Click Zero-Input Showcase resolution, catalog queue population, and batch campaign generation.
"""

import unittest
import asyncio
import json

from autolive.integrations.tiktok.showcase_sync import TikTokShowcaseSyncService, TikTokShowcaseItem
from autolive.api.routes import handle_tiktok_showcase_sync, handle_tiktok_showcase_status


class TestTikTokShowcaseSync(unittest.TestCase):

    def test_showcase_item_dto(self):
        item = TikTokShowcaseItem(
            product_id="SKU_TEST_01",
            name="Áo Polo Nam",
            base_price_vnd=299000.0,
            price_vnd=194350.0,
            discount_percent=35,
            stock=50,
            thumbnail_url="/assets/images/polo.jpg",
            category="Thời Trang",
            features="Co giãn 4 chiều",
        )
        d = item.to_dict()
        self.assertEqual(d["product_id"], "SKU_TEST_01")
        self.assertEqual(d["base_price_vnd"], 299000.0)
        self.assertEqual(d["price_vnd"], 194350.0)
        self.assertEqual(d["discount_percent"], 35)

    def test_sync_service_presets(self):
        service = TikTokShowcaseSyncService()

        # Fashion preset
        items_fashion = asyncio.run(service.sync_showcase("@shop_fashion_vietnam"))
        self.assertGreaterEqual(len(items_fashion), 1)
        self.assertEqual(items_fashion[0].category, "Thời Trang Nam")

        # Cosmetics preset
        items_cosmetics = asyncio.run(service.sync_showcase("@beauty_cosmetics_official"))
        self.assertGreaterEqual(len(items_cosmetics), 1)
        self.assertIn("Son", items_cosmetics[0].name)

        # Tech preset
        items_tech = asyncio.run(service.sync_showcase("@tech_audio_store"))
        self.assertGreaterEqual(len(items_tech), 1)
        self.assertIn("Tai Nghe", items_tech[0].name)

    def test_handle_tiktok_showcase_sync_endpoint(self):
        payload = {
            "username": "@fashion_shop",
            "tone": "VIRAL_GENZ",
            "persona": "MAI_LINH"
        }
        res = asyncio.run(handle_tiktok_showcase_sync(payload))
        self.assertEqual(res["status"], "success")
        self.assertGreaterEqual(res["synced_count"], 1)
        self.assertIn("products", res)

        # Status check
        status_res = handle_tiktok_showcase_status()
        self.assertEqual(status_res["status"], "success")
        self.assertGreaterEqual(status_res["synced_count"], 1)


if __name__ == "__main__":
    unittest.main()
