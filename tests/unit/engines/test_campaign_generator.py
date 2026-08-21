"""
Unit tests for CampaignGenerator Engine.
Tests persona consistency, tone variations, anti-repeat scrambler variants, and Anti-False Scarcity dynamic stock binding.
"""

import unittest

from autolive.engines.campaign_generator import (
    CampaignGenerator,
    CampaignTone,
    HostPersona,
    INDUSTRY_PRESETS,
)


class TestCampaignGenerator(unittest.TestCase):

    def setUp(self):
        self.generator = CampaignGenerator(storage_dir="data/test_campaigns")

    def test_generate_fast_clearance_with_real_stock(self):
        """Test FAST_CLEARANCE campaign with dynamic real stock and flash sale duration."""
        plan = self.generator.generate_campaign(
            product_name="Áo Polo Nam",
            price=300000.0,
            discount_percent=30,
            tone=CampaignTone.FAST_CLEARANCE,
            persona=HostPersona.MAI_LINH,
            key_features="Cotton 100%, thoáng mát",
            current_stock=12,
            flash_duration_m=5,
        )

        self.assertEqual(len(plan.segments), 4)
        self.assertEqual(plan.discount_price, 210000.0)

        # Verify dynamic truthful scarcity binding (Anti-False Scarcity)
        hook = plan.segments[0].script_vietnamese
        self.assertIn("12 suất", hook)
        self.assertIn("trong 5 phút", hook)
        self.assertNotIn("10 suất", hook)

        cta = plan.segments[3].script_vietnamese
        self.assertIn("12 chiếc", cta)
        self.assertNotIn("vài cái", cta)

    def test_generate_fast_clearance_without_stock(self):
        """Test FAST_CLEARANCE when stock is unknown: uses truthful generic wording without fabricating fake fixed quantities."""
        plan = self.generator.generate_campaign(
            product_name="Quần Jean Co Giãn",
            price=400000.0,
            discount_percent=25,
            tone=CampaignTone.FAST_CLEARANCE,
            persona=HostPersona.MINH_QUAN,
        )

        hook = plan.segments[0].script_vietnamese
        self.assertIn("số lượng ưu đãi có hạn", hook)
        self.assertNotIn("Duy nhất 10 suất", hook)

    def test_generate_elegant_luxury_and_persona_prompts(self):
        """Test ELEGANT_LUXURY tone and persona consistency in Veo 3 prompts."""
        plan = self.generator.generate_campaign(
            product_name="Đầm Dạ Hội Lụa",
            price=1200000.0,
            discount_percent=20,
            tone=CampaignTone.ELEGANT_LUXURY,
            persona=HostPersona.MAI_LINH,
        )

        self.assertEqual(plan.persona, HostPersona.MAI_LINH)
        for seg in plan.segments:
            # All 4 segments must have 3 script variants for anti-repeat scrambling
            self.assertEqual(len(seg.script_variants), 3)
            # Veo 3 prompt must specify 9:16 vertical and character descriptor
            self.assertIn("9:16", seg.veo3_prompt)

    def test_category_aware_tech_and_footwear_prompts(self):
        """Test that Tech products (Headphones) and Footwear (Flip-flops) generate specialized prompts and titles instead of clothing try-on."""
        # 1. Tech Product
        tech_plan = self.generator.generate_campaign(
            product_name="X12 Tai Nghe Retro Bluetooth",
            price=340000.0,
            discount_percent=41,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.HA_MY,
            key_features="Màng loa dynamic bass ấm, pin 30h, chống ồn ANC",
        )
        self.assertIn("Thiết Kế & Núm Phím", tech_plan.segments[1].title)
        self.assertIn("Trải Nghiệm Đeo & Thử Nghiệm Âm Thanh", tech_plan.segments[2].title)
        self.assertIn("tech demo", tech_plan.segments[2].veo3_prompt)
        self.assertNotIn("mặc thử", tech_plan.segments[2].title.lower())

        # 2. Footwear Product
        footwear_plan = self.generator.generate_campaign(
            product_name="Dép Kẹp Xỏ Ngón Cao Cấp",
            price=198000.0,
            discount_percent=38,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.MINH_QUAN,
            key_features="Đế cao su đúc chống trượt, uốn dẻo 90 độ, quai êm",
        )
        # 3. Home Appliance
        home_plan = self.generator.generate_campaign(
            product_name="Nồi Chiên Không Dầu 5L",
            price=899000.0,
            discount_percent=25,
            tone=CampaignTone.FAST_CLEARANCE,
            persona=HostPersona.MINH_QUAN,
            key_features="Dung tích 5L, công nghệ 360 hot air, chống dính",
        )
        self.assertIn("Thiết Kế Đa Năng", home_plan.segments[1].title)
        self.assertIn("home appliance demo", home_plan.segments[2].veo3_prompt)

        # 4. Food & Beverage
        food_plan = self.generator.generate_campaign(
            product_name="Trà Gạo Lứt Đông Trùng Hạ Thảo",
            price=150000.0,
            discount_percent=20,
            tone=CampaignTone.FRIENDLY_REVIEW,
            persona=HostPersona.MAI_LINH,
            key_features="100% organic thảo mộc, thanh lọc cơ thể, ngủ ngon",
        )
        self.assertIn("Nguyên Liệu Thảo Mộc", food_plan.segments[1].title)
        self.assertIn("Thưởng Thức Hương Vị", food_plan.segments[2].title)
        self.assertIn("gourmet beverage demo", food_plan.segments[2].veo3_prompt)


if __name__ == "__main__":
    unittest.main()
