"""
Unit tests for ProductVaultManager and TikTok Incremental Product Data Vault.
"""

import os
import shutil
import tempfile
import unittest

from autolive.integrations.tiktok.product_vault import ProductVaultManager


class TestProductVaultManager(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="test_vault_")
        self.vault_manager = ProductVaultManager(base_vault_dir=self.test_dir)

        # Create dummy image
        self.dummy_img_path = os.path.join(self.test_dir, "dummy_source.jpg")
        with open(self.dummy_img_path, "wb") as f:
            f.write(b"\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01\x01\x01\x00`\x00`\x00\x00\xFF\xDB")

        self.sample_product = {
            "product_id": "SKU_TEST_01",
            "name": "Áo Polo Thể Thao Nam Cao Cấp",
            "base_price_vnd": 299000.0,
            "price_vnd": 139900.0,
            "discount_percent": 53,
            "stock": 4800,
            "category": "Thời Trang Nam",
            "features": "Vải cá sấu cotton 100%, co giãn 4 chiều, thấm hút mồ hôi",
            "thumbnail_url": "/assets/images/polo.jpg",
            "veo3_prompt": "Cinematic 9:16 vertical commercial video",
        }

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_sync_new_product_creates_folder_and_files(self):
        """Test initial sync creates directory structure and files."""
        res = self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)
        
        self.assertEqual(res["status"], "created")
        folder = res["folder_path"]
        self.assertTrue(os.path.exists(folder))
        
        images_dir = os.path.join(folder, "images")
        self.assertTrue(os.path.exists(images_dir))
        
        thumb_file = os.path.join(images_dir, "thumbnail.jpg")
        self.assertTrue(os.path.exists(thumb_file))
        
        info_file = os.path.join(folder, "product_info.json")
        self.assertTrue(os.path.exists(info_file))

        desc_file = os.path.join(folder, "product_description.md")
        self.assertTrue(os.path.exists(desc_file))

        with open(desc_file, "r", encoding="utf-8") as f:
            desc_text = f.read()
            self.assertIn("Áo Polo Thể Thao Nam Cao Cấp", desc_text)
            self.assertIn("139,900 VNĐ", desc_text)
            self.assertIn("4,800 sản phẩm", desc_text)

    def test_incremental_sync_detects_unchanged(self):
        """Test second sync with identical product returns status 'unchanged'."""
        res1 = self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)
        self.assertEqual(res1["status"], "created")

        # Second sync with exact same data
        res2 = self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)
        self.assertEqual(res2["status"], "unchanged")

    def test_incremental_sync_detects_price_and_stock_update(self):
        """Test sync with updated price or stock updates files and returns status 'updated'."""
        self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)

        # Update price and stock
        updated_prod = dict(self.sample_product)
        updated_prod["price_vnd"] = 99000.0
        updated_prod["stock"] = 3500

        res = self.vault_manager.sync_product_to_vault(updated_prod, source_image_path=self.dummy_img_path)
        self.assertEqual(res["status"], "updated")

        vault = self.vault_manager.get_product_vault("SKU_TEST_01")
        self.assertIsNotNone(vault)
        self.assertEqual(vault["price_vnd"], 99000.0)
        self.assertEqual(vault["stock"], 3500)

    def test_list_all_vaults(self):
        """Test listing multiple synced product vaults."""
        prod2 = dict(self.sample_product)
        prod2["product_id"] = "SKU_TEST_02"
        prod2["name"] = "Dép Xỏ Ngón Cao Cấp"

        self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)
        self.vault_manager.sync_product_to_vault(prod2, source_image_path=self.dummy_img_path)

        all_vaults = self.vault_manager.list_all_vaults()
        self.assertEqual(len(all_vaults), 2)


if __name__ == "__main__":
    unittest.main()
