"""
Unit tests for Timing Engine.
Validates Vietnamese speech rate estimation, segment padding, and shot duration rebalancing.
"""

import unittest
from autolive.engines.timing_engine import (
    estimate_speech_duration,
    calculate_segment_duration,
    validate_and_rebalance_shot,
    DEFAULT_VN_WORDS_PER_SECOND,
)
from autolive.domain.models.shot import Shot, CameraSpec


class TestTimingEngine(unittest.TestCase):

    def test_estimate_speech_duration_empty_or_whitespace(self):
        self.assertEqual(estimate_speech_duration(""), 0.0)
        self.assertEqual(estimate_speech_duration("   "), 0.0)
        self.assertEqual(estimate_speech_duration(None), 0.0)

    def test_estimate_speech_duration_normal_vietnamese(self):
        text = "Áo polo thể thao nam cao cấp thoáng mát co giãn bốn chiều cực đẹp"
        words = text.split()
        self.assertEqual(len(words), 15)
        dur = estimate_speech_duration(text)
        expected = round(15 / DEFAULT_VN_WORDS_PER_SECOND + 0.6, 2)
        self.assertEqual(dur, expected)
        self.assertGreaterEqual(dur, 5.0)

    def test_calculate_segment_duration_bounds(self):
        # Very short text -> respects min_duration_s / default_duration_s
        short_text = "Chào cả nhà!"
        dur = calculate_segment_duration(short_text, default_duration_s=3.0, min_duration_s=2.5)
        self.assertGreaterEqual(dur, 2.5)

        # Very long text -> extends duration properly
        long_text = " ".join(["Sản phẩm tuyệt vời chất lượng cao giá tốt ưu đãi sốc duy nhất hôm nay"] * 5)
        long_dur = calculate_segment_duration(long_text, default_duration_s=3.0, max_duration_s=30.0)
        self.assertGreater(long_dur, 10.0)
        self.assertLessEqual(long_dur, 30.0)

    def test_validate_and_rebalance_shot_expands_budget_if_needed(self):
        dialogue = "Chào mừng quý khách đến với livestream! Áo polo thể thao giảm sốc hôm nay!"
        shot = Shot(
            shot_id="shot_1",
            segment_type="HOOK",
            dialogue=dialogue,
            dialogue_variants=[dialogue],
            duration_budget_s=2.0,  # Small initial budget
            camera=CameraSpec(shot_size="MEDIUM", movement="STATIC", purpose="Host greeting"),
        )
        rebalanced = validate_and_rebalance_shot(shot, max_duration_s=20.0)
        req_duration = estimate_speech_duration(dialogue)
        self.assertGreaterEqual(rebalanced.duration_budget_s, req_duration)


if __name__ == "__main__":
    unittest.main()
