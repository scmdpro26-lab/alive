"""
Unit tests for PromptCompiler.
Verifies section assembly, multi-model rendering (Veo 3, Kling, Runway), and duration synchronization.
"""

import unittest
from autolive.domain.models.shot import (
    Shot,
    CameraSpec,
    PersonaRef,
    ProductFacts,
    ProductCategory,
    ContinuityConstraints,
)
from autolive.engines.prompt_compiler import PromptCompiler


class TestPromptCompiler(unittest.TestCase):

    def setUp(self):
        self.persona = PersonaRef(
            persona_id="MAI_LINH",
            name="Mai Linh",
            descriptor="stunningly attractive 24-year-old Vietnamese female creator Mai Linh",
        )
        self.product = ProductFacts(
            product_id="SKU_POLO",
            name="Áo Polo Thể Thao Cao Cấp",
            category=ProductCategory.FASHION,
            base_price_vnd=299000.0,
            price_vnd=199000.0,
            discount_percent=33,
            stock=50,
            verified_features=["Cotton 100%", "co giãn 4 chiều"],
        )

    def test_compile_veo3_hook_duration_and_sections(self):
        shot = Shot(
            shot_id="shot_hook",
            segment_type="HOOK",
            dialogue="Dạ em chào cả nhà yêu!",
            dialogue_variants=["Dạ em chào cả nhà yêu!"],
            duration_budget_s=4.2,
            camera=CameraSpec(shot_size="MEDIUM", movement="STATIC", purpose="Greeting"),
            persona=self.persona,
            product=self.product,
        )

        compiled = PromptCompiler.compile(shot, model_target="veo3")
        self.assertEqual(compiled.model_target, "veo3")
        self.assertEqual(compiled.duration_s, 4.2)
        self.assertIn("--duration 4s", compiled.final_text)
        self.assertIn("Mai Linh", compiled.final_text)
        self.assertIn("Áo Polo Thể Thao Cao Cấp", compiled.final_text)
        self.assertIn("--ar 9:16", compiled.final_text)

    def test_compile_kling_and_runway_adapters(self):
        shot = Shot(
            shot_id="shot_cta",
            segment_type="CTA",
            dialogue="Bấm giỏ hàng ngay nha!",
            dialogue_variants=["Bấm giỏ hàng ngay nha!"],
            duration_budget_s=3.0,
            camera=CameraSpec(shot_size="MEDIUM", movement="STATIC", purpose="CTA"),
            persona=self.persona,
            product=self.product,
        )

        kling_compiled = PromptCompiler.compile(shot, model_target="kling")
        self.assertIn("--aspect 9:16", kling_compiled.final_text)
        self.assertIn("--duration 3s", kling_compiled.final_text)

        runway_compiled = PromptCompiler.compile(shot, model_target="runway")
        self.assertIn("9:16 vertical, 3s", runway_compiled.final_text)


if __name__ == "__main__":
    unittest.main()
