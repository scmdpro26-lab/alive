"""
Unit tests for OBS Auto Setup non-destructive preservation and 9:16 auto-fit bounds.
"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autolive.integrations.obs.auto_setup import (
    generate_scmd_scene_collection,
    auto_configure_obs_profile,
    auto_configure_obs_websocket,
)


class TestOBSAutoSetup(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.mock_obs_dir = Path(self.temp_dir.name) / "obs-studio"
        self.mock_obs_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        self.temp_dir.cleanup()

    @patch("autolive.integrations.obs.auto_setup.get_obs_appdata_dir")
    def test_generate_new_scene_collection_with_auto_fit_bounds(self, mock_get_dir):
        mock_get_dir.return_value = self.mock_obs_dir

        ok = generate_scmd_scene_collection(auth_token="TEST_TOKEN_123", force_overwrite=True)
        self.assertTrue(ok)

        scene_file = self.mock_obs_dir / "basic" / "scenes" / "SCMD_Auto_Live.json"
        self.assertTrue(scene_file.is_file())

        with open(scene_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(data["name"], "SCMD_Auto_Live")
        self.assertEqual(data["resolution"], {"x": 1080, "y": 1920})

        # Verify browser source settings
        browser_src = next(s for s in data["sources"] if s["name"] == "SCMD_AI_MC_OVERLAY" and s["id"] == "browser_source")
        self.assertIn("token=TEST_TOKEN_123", browser_src["settings"]["url"])
        self.assertEqual(browser_src["settings"]["width"], 1080)
        self.assertEqual(browser_src["settings"]["height"], 1920)

        # Verify scene items have bounds_type: 2 (Scale to inner bounds) and bounds 1080x1920
        main_scene = next(s for s in data["sources"] if s["name"] == "LIVE_MAIN" and s["id"] == "scene")
        item = main_scene["settings"]["items"][0]
        self.assertEqual(item["name"], "SCMD_AI_MC_OVERLAY")
        self.assertEqual(item["bounds_type"], 2)
        self.assertEqual(item["bounds"], {"x": 1080.0, "y": 1920.0})
        self.assertEqual(item["align"], 5)

    @patch("autolive.integrations.obs.auto_setup.get_obs_appdata_dir")
    def test_preserve_existing_scene_collection_non_destructive(self, mock_get_dir):
        mock_get_dir.return_value = self.mock_obs_dir

        # 1. Create initial scene collection
        generate_scmd_scene_collection(auth_token="INITIAL_TOKEN", force_overwrite=True)
        scene_file = self.mock_obs_dir / "basic" / "scenes" / "SCMD_Auto_Live.json"

        # 2. Simulate user adding a custom source and custom position in OBS
        with open(scene_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        data["sources"].append({
            "id": "text_gdiplus_v2",
            "name": "MY_CUSTOM_BANNER",
            "settings": {"text": "Hot Sale 50%"}
        })
        with open(scene_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        # 3. Call generate_scmd_scene_collection without force_overwrite
        ok = generate_scmd_scene_collection(auth_token="NEW_DYNAMIC_TOKEN", force_overwrite=False)
        self.assertTrue(ok)

        # 4. Verify custom source is still preserved!
        with open(scene_file, "r", encoding="utf-8") as f:
            saved_data = json.load(f)

        custom_src = next((s for s in saved_data["sources"] if s["name"] == "MY_CUSTOM_BANNER"), None)
        self.assertIsNotNone(custom_src, "Custom user source must NOT be wiped out!")

        # 5. Verify token was safely updated
        browser_src = next(s for s in saved_data["sources"] if s["name"] == "SCMD_AI_MC_OVERLAY" and s["id"] == "browser_source")
        self.assertIn("token=NEW_DYNAMIC_TOKEN", browser_src["settings"]["url"])

    @patch("autolive.integrations.obs.auto_setup.get_obs_appdata_dir")
    def test_auto_configure_profile_and_websocket(self, mock_get_dir):
        mock_get_dir.return_value = self.mock_obs_dir

        profile_ok = auto_configure_obs_profile()
        self.assertTrue(profile_ok)
        profile_ini = self.mock_obs_dir / "basic" / "profiles" / "SCMD_Profile" / "basic.ini"
        self.assertTrue(profile_ini.is_file())
        content = profile_ini.read_text(encoding="utf-8")
        self.assertIn("BaseCX=1080", content)
        self.assertIn("BaseCY=1920", content)

        ws_ok = auto_configure_obs_websocket(password="secret123")
        self.assertTrue(ws_ok)
        ws_json = self.mock_obs_dir / "plugin_config" / "obs-websocket" / "config.json"
        self.assertTrue(ws_json.is_file())
        with open(ws_json, "r", encoding="utf-8") as f:
            ws_data = json.load(f)
        self.assertEqual(ws_data["server_password"], "secret123")
        self.assertTrue(ws_data["server_enabled"])


if __name__ == "__main__":
    unittest.main()
