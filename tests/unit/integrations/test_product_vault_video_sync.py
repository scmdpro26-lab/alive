"""
Test Suite: Product Vault Video Management & Context-Aware Smart Selector.
Validates:
  1. ProductVaultManager video folder creation & metadata persistence.
  2. Saving video bytes/files & Path Traversal security barriers.
  3. Smart Context-Aware Video Selection for 4 live broadcast segments:
     - Segment 1: Hook / Intro
     - Segment 2: Closeup / Fabric / Specs
     - Segment 3: Try-On / Model / Form
     - Segment 4: CTA / Deal / Flash Sale
  4. Integration with sync_product_pin & timeline segment video mapping.
"""

import os
import shutil
import tempfile
import unittest

from autolive.integrations.tiktok.product_vault import ProductVaultManager
from autolive.app.lifecycle import SystemContainer


class TestProductVaultVideoSync(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="test_vault_video_")
        self.vault_manager = ProductVaultManager(base_vault_dir=self.test_dir)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_video_directory_created_on_sync(self):
        """Vault sync creates videos/ directory alongside images/."""
        product_data = {
            "product_id": "SKU_POLO_01",
            "name": "Áo Polo Thể Thao Cao Cấp",
            "base_price_vnd": 299000,
            "price_vnd": 194000,
            "discount_percent": 35,
            "stock": 25,
            "category": "Thời Trang Nam",
        }
        res = self.vault_manager.sync_product_to_vault(product_data)
        folder = res["folder_path"]
        videos_dir = os.path.join(folder, "videos")
        images_dir = os.path.join(folder, "images")

        self.assertTrue(os.path.exists(videos_dir))
        self.assertTrue(os.path.exists(images_dir))
        self.assertIn("videos", res["metadata"])

    def test_save_product_video_bytes_and_listing(self):
        """Saves video bytes into product vault and lists with valid metadata."""
        dummy_video_data = b"FAKE_MP4_HEADER_CONTENT_DATA_12345"
        save_res = self.vault_manager.save_product_video_bytes(
            product_id="SKU_POLO_01",
            video_bytes=dummy_video_data,
            filename="hook_intro.mp4",
            segment_tag="HOOK",
        )
        self.assertEqual(save_res["status"], "success")
        self.assertEqual(save_res["filename"], "hook_intro.mp4")
        self.assertTrue(os.path.exists(save_res["saved_path"]))

        # List videos
        vids = self.vault_manager.list_product_videos("SKU_POLO_01")
        self.assertEqual(len(vids), 1)
        self.assertEqual(vids[0]["video_url"], "/api/vault/video/SKU_POLO_01/hook_intro.mp4")

    def test_path_traversal_blocked_on_video_save(self):
        """Rejects unsafe product IDs or filenames attempting directory traversal."""
        dummy_data = b"TEST"
        with self.assertRaises(ValueError):
            self.vault_manager.save_product_video_bytes(
                product_id="../../etc/passwd",
                video_bytes=dummy_data,
                filename="evil.mp4",
            )

    def test_smart_context_selection_all_4_segments_matched(self):
        """When 4 distinct segment videos exist, maps each segment to its exact matching video."""
        prod_id = "SKU_JEAN_02"
        # Seed 4 videos with keywords
        self.vault_manager.save_product_video_bytes(prod_id, b"v1", "1_hook_overview.mp4")
        self.vault_manager.save_product_video_bytes(prod_id, b"v2", "2_closeup_chat_vai.mp4")
        self.vault_manager.save_product_video_bytes(prod_id, b"v3", "3_tryon_model_form.mp4")
        self.vault_manager.save_product_video_bytes(prod_id, b"v4", "4_cta_chot_don_deal.mp4")

        resolved = self.vault_manager.resolve_smart_segment_videos(prod_id)
        self.assertEqual(len(resolved), 4)

        self.assertIn("1_hook_overview.mp4", resolved[1]["video_url"])
        self.assertIn("2_closeup_chat_vai.mp4", resolved[2]["video_url"])
        self.assertIn("3_tryon_model_form.mp4", resolved[3]["video_url"])
        self.assertIn("4_cta_chot_don_deal.mp4", resolved[4]["video_url"])

        for seg in (1, 2, 3, 4):
            self.assertEqual(resolved[seg]["source"], "PRODUCT_VAULT_EXACT_MATCH")

    def test_smart_context_selection_single_video_distribution(self):
        """When only 1 video exists in vault, shares it across all 4 segments."""
        prod_id = "SKU_SINGLE_VID"
        self.vault_manager.save_product_video_bytes(prod_id, b"v_full", "product_showcase_full.mp4")

        resolved = self.vault_manager.resolve_smart_segment_videos(prod_id)
        self.assertEqual(len(resolved), 4)

        for seg in (1, 2, 3, 4):
            self.assertIn("product_showcase_full.mp4", resolved[seg]["video_url"])
            self.assertEqual(resolved[seg]["source"], "PRODUCT_VAULT_SINGLE")

    def test_smart_context_selection_zero_video_fallback(self):
        """When 0 videos exist in vault, falls back gracefully to standard real host footage."""
        prod_id = "SKU_NO_VIDEOS"
        resolved = self.vault_manager.resolve_smart_segment_videos(prod_id)
        self.assertEqual(len(resolved), 4)

        self.assertEqual(resolved[1]["video_url"], "/assets/videos/video1.mp4")
        self.assertEqual(resolved[2]["video_url"], "/assets/videos/1.mp4")
        self.assertEqual(resolved[3]["video_url"], "/assets/videos/2.mp4")
        self.assertEqual(resolved[4]["video_url"], "/assets/videos/3.mp4")
        self.assertEqual(resolved[1]["source"], "DEFAULT_FALLBACK")


class TestSystemLifecycleVideoSync(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.system = SystemContainer()

    async def test_sync_product_pin_maps_smart_videos(self):
        """sync_product_pin populates TimelineSegments with resolved smart video URLs."""
        res = await self.system.sync_product_pin("SKU_POLO_01")
        self.assertEqual(res["status"], "success")

        segments = self.system.timeline_engine.get_all_segments()
        self.assertGreaterEqual(len(segments), 4)
        for s in segments:
            self.assertIsNotNone(s.video_url)
            self.assertTrue(len(s.video_url) > 0)


if __name__ == "__main__":
    unittest.main()
