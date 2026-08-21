"""
Unit tests for AssetResolver.
Verifies that assets are correctly bounded by category and never falsely contaminate other categories (Fixes P0-05).
"""

import unittest
from autolive.engines.asset_resolver import AssetResolver
from autolive.domain.models.shot import ProductCategory


class TestAssetResolver(unittest.TestCase):

    def test_fashion_category_resolves_valid_polo_assets(self):
        # Segment 2 BODY_CLOSEUP -> polo fabric closeup
        asset_2 = AssetResolver.resolve(ProductCategory.FASHION, "BODY_CLOSEUP")
        self.assertEqual(asset_2.video_file_name, "polo_fabric_closeup.mp4")
        self.assertEqual(asset_2.broll_layout, "FULL_SCREEN")
        self.assertTrue(asset_2.is_auto_trimmed)

        # Segment 3 BODY_MODEL -> polo tryon model
        asset_3 = AssetResolver.resolve(ProductCategory.FASHION, "BODY_MODEL")
        self.assertEqual(asset_3.video_file_name, "polo_tryon_model.mp4")
        self.assertEqual(asset_3.broll_layout, "PIP_CORNER")
        self.assertTrue(asset_3.is_auto_trimmed)

    def test_non_fashion_categories_never_receive_polo_assets(self):
        non_fashion_cats = [
            ProductCategory.HOME,
            ProductCategory.FOOD,
            ProductCategory.TECH,
            ProductCategory.FOOTWEAR,
            ProductCategory.COSMETICS,
            ProductCategory.GENERAL,
        ]

        for cat in non_fashion_cats:
            for seg_type in ["HOOK", "BODY_CLOSEUP", "BODY_MODEL", "CTA"]:
                asset = AssetResolver.resolve(cat, seg_type)
                # Must NEVER return polo video files for non-fashion products!
                if asset.video_file_name:
                    self.assertNotIn("polo", asset.video_file_name.lower(), f"Category {cat} improperly received polo video!")
                else:
                    self.assertIsNone(asset.video_file_name)
                    self.assertIsNone(asset.video_url)
                    self.assertEqual(asset.broll_layout, "NONE")
                    self.assertFalse(asset.is_auto_trimmed)

    def test_custom_video_override(self):
        asset = AssetResolver.resolve(
            ProductCategory.HOME,
            "BODY_CLOSEUP",
            custom_video_file="custom_airfryer.mp4",
            custom_video_url="/uploads/custom_airfryer.mp4",
        )
        self.assertEqual(asset.video_file_name, "custom_airfryer.mp4")
        self.assertEqual(asset.video_url, "/uploads/custom_airfryer.mp4")
        self.assertEqual(asset.broll_layout, "FULL_SCREEN")
        self.assertTrue(asset.is_auto_trimmed)


if __name__ == "__main__":
    unittest.main()
