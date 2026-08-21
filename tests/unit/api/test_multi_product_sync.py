"""
Unit tests for Multi-Product Timeline & Video Package Synchronization (Cải Tiến Multi-Product).
Verifies that 4 independent script and video packages can be synced simultaneously
and cleanly dispatched to ProductSequencer and QueueEngine.
"""

import unittest
import asyncio

from autolive.api.routes import handle_multi_product_timeline_sync, handle_tiktok_showcase_sync
from autolive.app.main import system
from autolive.domain.models.enums import ProductLifecycleState


class TestMultiProductTimelineSync(unittest.TestCase):

    def test_multi_product_timeline_sync_success(self):
        payload = {
            "products": [
                {
                    "product_id": "SKU_POLO_01",
                    "name": "Áo Polo Thể Thao",
                    "price": 299999,
                    "discount_percent": 53,
                    "category": "Thời Trang Nam",
                    "features": "Vải cá sấu co giãn",
                    "segments": [
                        {"segment_index": 1, "title": "Hook", "script_text": "Chào cả nhà", "duration_s": 5.0, "video_url": "/assets/videos/video1.mp4"},
                        {"segment_index": 2, "title": "B-roll", "script_text": "Vải co giãn 4 chiều", "duration_s": 6.0, "video_url": "/assets/videos/1.mp4"},
                        {"segment_index": 3, "title": "Model", "script_text": "Mặc lên form cực chuẩn", "duration_s": 5.5, "video_url": "/assets/videos/2.mp4"},
                        {"segment_index": 4, "title": "CTA", "script_text": "Bấm giỏ hàng ngay", "duration_s": 4.5, "video_url": "/assets/videos/3.mp4"},
                    ]
                },
                {
                    "product_id": "SKU_DEP_02",
                    "name": "Dép Kẹp Cao Cấp",
                    "price": 198000,
                    "discount_percent": 38,
                    "category": "Giày Dép",
                    "features": "Đế cao su đúc nguyên khối",
                    "segments": [
                        {"segment_index": 1, "title": "Hook Dép", "script_text": "Dép siêu êm đây", "duration_s": 5.0, "video_url": "/assets/videos/video1.mp4"},
                        {"segment_index": 2, "title": "B-roll Dép", "script_text": "Bẻ cong không gãy", "duration_s": 6.0, "video_url": "/assets/videos/1.mp4"},
                        {"segment_index": 3, "title": "Model Dép", "script_text": "Đi êm chân", "duration_s": 5.5, "video_url": "/assets/videos/2.mp4"},
                        {"segment_index": 4, "title": "CTA Dép", "script_text": "Đặt ngay hôm nay", "duration_s": 4.5, "video_url": "/assets/videos/3.mp4"},
                    ]
                }
            ],
            "active_product_id": "SKU_POLO_01"
        }

        res = asyncio.run(handle_multi_product_timeline_sync(payload))
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["synced_products_count"], 2)
        self.assertEqual(res["active_product_id"], "SKU_POLO_01")
        self.assertTrue(res["sequencer_enabled"])

        # Check queue
        polo = system.queue_engine.queue.get_product("SKU_POLO_01")
        self.assertIsNotNone(polo)
        self.assertEqual(polo.script.hook_script, "Chào cả nhà")
        self.assertEqual(polo.content.hook_video_url, "/assets/videos/video1.mp4")

        dep = system.queue_engine.queue.get_product("SKU_DEP_02")
        self.assertIsNotNone(dep)
        self.assertEqual(dep.script.hook_script, "Dép siêu êm đây")
        self.assertEqual(dep.content.broll_video_url, "/assets/videos/1.mp4")


if __name__ == "__main__":
    unittest.main()
