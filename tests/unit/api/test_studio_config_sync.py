"""
Unit tests for Studio Configuration Synchronization (3-Layer Visual & Audio BGM).
Tests GET /api/studio/config, POST /api/studio/config, and /api/state enrichment.
"""

import unittest
from autolive.api.routes import (
    handle_get_studio_config,
    handle_post_studio_config,
    get_show_state_dto,
)
from autolive.app.lifecycle import system


class TestStudioConfigSync(unittest.TestCase):
    """Verify Studio 3-layer configuration synchronization across Backend, Dashboard and Overlay."""

    def test_get_default_studio_config(self):
        """GET /api/studio/config returns standard default configuration."""
        res = handle_get_studio_config()
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["code"], 200)
        self.assertIn("studio_config", res)

        cfg = res["studio_config"]
        self.assertIn("shop_name", cfg)
        self.assertIn("shop_slogan", cfg)
        self.assertIn("category_tag", cfg)
        self.assertIn("card_display_mode", cfg)
        self.assertIn("layer1_global_layout", cfg)
        self.assertIn("layer3_mc_enabled", cfg)
        self.assertIn("layer3_mc_position", cfg)
        self.assertIn("layer3_ai_voice", cfg)
        self.assertIn("audio_bgm_track", cfg)
        self.assertIn("audio_bgm_volume", cfg)

    def test_post_studio_config_flat_payload(self):
        """POST /api/studio/config updates state slices from flat JSON payload."""
        payload = {
            "shop_name": "SCMD FLAGSHIP STORE",
            "shop_slogan": "Chất Lượng Vượt Trội",
            "category_tag": "🔥 TOP 1 TRENDING",
            "card_display_mode": "URGENCY",
            "layer1_global_layout": "FULL_SCREEN",
            "layer3_mc_enabled": True,
            "layer3_mc_position": "MID_LEFT",
            "layer3_ai_voice": "vi-VN-MaiPhuongNeural",
            "audio_bgm_track": "edm_sale",
            "audio_bgm_volume": 45,
        }
        res = handle_post_studio_config(payload)
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["code"], 200)

        cfg = res["studio_config"]
        self.assertEqual(cfg["shop_name"], "SCMD FLAGSHIP STORE")
        self.assertEqual(cfg["shop_slogan"], "Chất Lượng Vượt Trội")
        self.assertEqual(cfg["category_tag"], "🔥 TOP 1 TRENDING")
        self.assertEqual(cfg["card_display_mode"], "URGENCY")
        self.assertEqual(cfg["layer3_mc_position"], "MID_LEFT")
        self.assertEqual(cfg["layer3_ai_voice"], "vi-VN-MaiPhuongNeural")
        self.assertEqual(cfg["audio_bgm_track"], "edm_sale")
        self.assertEqual(cfg["audio_bgm_volume"], 45)

        # Verify state enrichment in /api/state DTO
        state_dto = get_show_state_dto()
        self.assertIn("studio_config", state_dto)
        self.assertEqual(state_dto["studio_config"]["shop_name"], "SCMD FLAGSHIP STORE")
        self.assertEqual(state_dto["studio_config"]["card_display_mode"], "URGENCY")

    def test_post_studio_config_nested_payload(self):
        """POST /api/studio/config accepts nested studio form layout structure."""
        payload = {
            "layer1": {
                "globalLayout": "PIP_CORNER",
            },
            "layer2": {
                "shopName": "TIKTOK LIVE MALL",
                "slogan": "Săn Deal Khủng",
                "categoryTag": "⚡ GIÁ TỐT NHẤT",
                "cardMode": "HIGHLIGHT",
            },
            "layer3": {
                "enabled": True,
                "position": "MID_CENTER",
                "voiceId": "vi-VN-NamMinhNeural",
            },
            "audio_bgm": {
                "track": "lofi_chill",
                "volume": 20,
            },
        }
        res = handle_post_studio_config(payload)
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["code"], 200)

        cfg = res["studio_config"]
        self.assertEqual(cfg["shop_name"], "TIKTOK LIVE MALL")
        self.assertEqual(cfg["shop_slogan"], "Săn Deal Khủng")
        self.assertEqual(cfg["category_tag"], "⚡ GIÁ TỐT NHẤT")
        self.assertEqual(cfg["card_display_mode"], "HIGHLIGHT")
        self.assertEqual(cfg["layer1_global_layout"], "PIP_CORNER")
        self.assertEqual(cfg["layer3_mc_position"], "MID_CENTER")
        self.assertEqual(cfg["layer3_ai_voice"], "vi-VN-NamMinhNeural")
        self.assertEqual(cfg["audio_bgm_track"], "lofi_chill")
        self.assertEqual(cfg["audio_bgm_volume"], 20)

    def test_post_invalid_payload_rejected(self):
        """POST /api/studio/config with invalid payload returns 400."""
        res = handle_post_studio_config("invalid_string_payload")
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["code"], 400)


if __name__ == "__main__":
    unittest.main()
