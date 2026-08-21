"""
Unit tests for Audio Orchestration & Music REST API endpoints.
"""

import unittest
from autolive.api.routes import (
    handle_get_audio_telemetry,
    handle_get_music_tracks,
    handle_set_music_scene,
    handle_audio_emergency_mute,
    get_show_state_dto,
)
from autolive.app.lifecycle import system


class TestAudioOrchestrationAPI(unittest.TestCase):
    """Test audio telemetry, music catalogue, and emergency mute API endpoints."""

    def test_get_audio_telemetry(self):
        """Verify GET /api/audio/telemetry returns director, mixer, and music engine metrics."""
        res = handle_get_audio_telemetry()
        self.assertEqual(res["status"], "success")

        # Audio Director Telemetry
        self.assertIn("audio_director", res)
        dir_tel = res["audio_director"]
        self.assertIn("foreground_owner", dir_tel)
        self.assertIn("foreground_bus", dir_tel)
        self.assertIn("recent_logs", dir_tel)

        # Audio Mixer Telemetry
        self.assertIn("audio_mixer", res)
        mix_tel = res["audio_mixer"]
        self.assertIn("bus_gains", mix_tel)
        self.assertIn("VIDEO", mix_tel["bus_gains"])
        self.assertIn("MUSIC", mix_tel["bus_gains"])
        self.assertIn("MC", mix_tel["bus_gains"])
        self.assertIn("envelope", mix_tel)
        self.assertEqual(mix_tel["envelope"]["attack_ms"], 200)

        # Music Engine Status
        self.assertIn("music_engine", res)
        music_tel = res["music_engine"]
        self.assertIn("current_scene", music_tel)
        self.assertIn("license", music_tel)
        self.assertEqual(music_tel["license"], "ROYALTY_FREE")

    def test_get_music_tracks(self):
        """Verify GET /api/music/tracks returns list of seeded royalty-free tracks."""
        tracks = handle_get_music_tracks()
        self.assertIsInstance(tracks, list)
        self.assertGreaterEqual(len(tracks), 4)

        for track in tracks:
            self.assertIn("track_id", track)
            self.assertIn("title", track)
            self.assertIn("mood", track)
            self.assertIn("energy_level", track)
            self.assertIn("bpm", track)
            self.assertEqual(track["license_type"], "ROYALTY_FREE")

    def test_set_music_scene(self):
        """Verify POST /api/music/scene transitions background music track."""
        res = handle_set_music_scene({"scene": "FLASH_SALE"})
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["scene"], "FLASH_SALE")
        self.assertEqual(res["track_id"], "track_flash_sale_urgent")
        self.assertAlmostEqual(res["volume"], 0.28, places=2)

        # Transition to Try-on / Showcase
        res2 = handle_set_music_scene({"scene": "TRYON"})
        self.assertEqual(res2["status"], "success")
        self.assertEqual(res2["track_id"], "track_chill_acoustic")
        self.assertAlmostEqual(res2["volume"], 0.18, places=2)

    def test_audio_emergency_mute(self):
        """Verify POST /api/audio/mute_all triggers emergency silence across buses."""
        res = handle_audio_emergency_mute()
        self.assertEqual(res["status"], "success")
        self.assertIn("ngắt âm thanh khẩn cấp", res["message"])

        # Check that music engine is paused
        self.assertFalse(system.music_engine.is_playing)

    def test_show_state_dto_enriched_with_audio_telemetry(self):
        """Verify /api/state contains live audio_telemetry snapshot."""
        state_dto = get_show_state_dto()
        self.assertIn("audio_telemetry", state_dto)

        audio_tel = state_dto["audio_telemetry"]
        self.assertIn("foreground_audio_owner", audio_tel)
        self.assertIn("foreground_audio_bus", audio_tel)
        self.assertIn("bus_volumes", audio_tel)
        self.assertIn("music_current_track", audio_tel)
        self.assertIn("envelope", audio_tel)


if __name__ == "__main__":
    unittest.main()
