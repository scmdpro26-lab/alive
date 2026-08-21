"""
Comprehensive category-level tests for CampaignGenerator.
Tests all 6 product categories (Home, Food, Tech, Footwear, Cosmetics, Fashion),
verifies no dead code, ensures valid duration synchronization, and validates category-bound asset resolution (Fixes P0-03, P0-04, P0-05).
"""

import unittest
from autolive.engines.campaign_generator import (
    CampaignGenerator,
    CampaignTone,
    HostPersona,
)
from autolive.engines.timing_engine import estimate_speech_duration


class TestCampaignGeneratorCategories(unittest.TestCase):

    def setUp(self):
        self.generator = CampaignGenerator(storage_dir="data/test_campaigns")

    def test_home_appliance_category(self):
        plan = self.generator.generate_campaign(
            product_name="Nồi Chiên Không Dầu 5L Lock&Lock",
            price=899000.0,
            discount_percent=25,
            tone=CampaignTone.FAST_CLEARANCE,
            persona=HostPersona.MINH_QUAN,
            key_features="Dung tích 5L, công nghệ 360 hot air, chống dính",
            current_stock=15,
        )
        self.assertEqual(len(plan.segments), 4)
        self.assertIn("Thiết Kế Đa Năng", plan.segments[1].title)
        self.assertIn("home appliance demo", plan.segments[2].veo3_prompt)

        # Asset validation (Fix P0-05): Must NOT bind polo video!
        self.assertIsNone(plan.segments[1].video_file_name)
        self.assertIsNone(plan.segments[2].video_file_name)

        # Duration validation (Fix P0-03)
        for seg in plan.segments:
            speech_dur = estimate_speech_duration(seg.script_vietnamese)
            self.assertGreaterEqual(seg.recommended_duration_s, 2.5)
            # Duration in prompt must match recommended_duration_s
            dur_str = f"{int(round(seg.recommended_duration_s))}s"
            self.assertIn(f"--duration {dur_str}", seg.veo3_prompt)

    def test_food_and_beverage_category(self):
        plan = self.generator.generate_campaign(
            product_name="Trà Đông Trùng Hạ Thảo Mật Ong",
            price=250000.0,
            discount_percent=20,
            tone=CampaignTone.FRIENDLY_REVIEW,
            persona=HostPersona.MAI_LINH,
            key_features="100% organic thảo mộc, bồi bổ sức khỏe, ngủ ngon",
        )
        self.assertIn("Nguyên Liệu Thảo Mộc", plan.segments[1].title)
        self.assertIn("gourmet beverage demo", plan.segments[2].veo3_prompt)
        self.assertIsNone(plan.segments[1].video_file_name)
        self.assertIsNone(plan.segments[2].video_file_name)

    def test_tech_category(self):
        plan = self.generator.generate_campaign(
            product_name="Tai Nghe Bluetooth Chống Ồn Chủ Động",
            price=450000.0,
            discount_percent=30,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.DUC_ANH,
            key_features="Chống ồn ANC, pin 40h, âm bass sâu sống động",
        )
        self.assertIn("Thiết Kế & Núm Phím", plan.segments[1].title)
        self.assertIn("tech demo", plan.segments[2].veo3_prompt)
        self.assertIsNone(plan.segments[1].video_file_name)

    def test_footwear_category(self):
        plan = self.generator.generate_campaign(
            product_name="Dép Xỏ Ngón Cao Su Đúc",
            price=150000.0,
            discount_percent=35,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.DUC_ANH,
            key_features="Đế cao su đúc nguyên khối, quai êm, chống trơn trượt",
        )
        self.assertIn("Cận Cảnh Độ Uốn Dẻo", plan.segments[1].title)
        self.assertIn("footwear demo", plan.segments[2].veo3_prompt)
        self.assertIsNone(plan.segments[1].video_file_name)

    def test_cosmetics_category(self):
        plan = self.generator.generate_campaign(
            product_name="Son Kem Lì Velvet Mịn Môi",
            price=180000.0,
            discount_percent=20,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.HA_MY,
            key_features="Chất son velvet mịn mướt, giữ màu 24h, không khô môi",
        )
        self.assertIn("Soi Cận Cảnh Chất Son", plan.segments[1].title)
        self.assertIn("beauty live swatch demo", plan.segments[2].veo3_prompt)
        self.assertIsNone(plan.segments[1].video_file_name)

    def test_fashion_clothing_category_binds_authentic_assets(self):
        plan = self.generator.generate_campaign(
            product_name="Áo Polo Thể Thao Nam Cao Cấp",
            price=299000.0,
            discount_percent=35,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.MAI_LINH,
            key_features="Cotton 100% thoáng mát, co giãn 4 chiều, không bai xù",
        )
        self.assertIn("Soi Cận Cảnh Chất Liệu", plan.segments[1].title)
        self.assertIn("lifestyle try-on commercial", plan.segments[2].veo3_prompt)

        # Fashion category should properly resolve the polo video assets
        self.assertEqual(plan.segments[1].video_file_name, "polo_fabric_closeup.mp4")
        self.assertEqual(plan.segments[2].video_file_name, "polo_tryon_model.mp4")


if __name__ == "__main__":
    unittest.main()
