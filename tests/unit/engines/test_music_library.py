"""
Unit tests for MusicLibrary and MusicEngine.
"""

import time
import unittest

from autolive.engines.music_library import MusicTrack, MusicLibrary, MusicEngine


class TestMusicLibrary(unittest.TestCase):
    """Test MusicLibrary catalogue lookup, filtering, and seeding."""

    def setUp(self):
        self.library = MusicLibrary()

    def test_default_seeded_catalogue(self):
        """Verify standard royalty-free catalogue is seeded with correct metadata."""
        tracks = self.library.get_all_tracks()
        self.assertGreaterEqual(len(tracks), 4)

        fashion_track = self.library.get_track("track_fashion_upbeat")
        self.assertIsNotNone(fashion_track)
        self.assertEqual(fashion_track.mood, "Upbeat")
        self.assertEqual(fashion_track.energy_level, 4)
        self.assertEqual(fashion_track.bpm, 124)
        self.assertEqual(fashion_track.license_type, "ROYALTY_FREE")

        flash_sale = self.library.get_track("track_flash_sale_urgent")
        self.assertIsNotNone(flash_sale)
        self.assertEqual(flash_sale.energy_level, 5)
        self.assertEqual(flash_sale.bpm, 132)

    def test_query_by_mood(self):
        """Filter tracks by mood string (case-insensitive)."""
        upbeat_tracks = self.library.get_tracks_by_mood("upbeat")
        self.assertTrue(any(t.track_id == "track_fashion_upbeat" for t in upbeat_tracks))

        warm_tracks = self.library.get_tracks_by_mood("Warm")
        self.assertTrue(any(t.track_id == "track_chill_acoustic" for t in warm_tracks))

        urgent_tracks = self.library.get_tracks_by_mood("URGENT")
        self.assertTrue(any(t.track_id == "track_flash_sale_urgent" for t in urgent_tracks))

    def test_query_by_scene(self):
        """Filter tracks by livestream scene stage."""
        intro_tracks = self.library.get_tracks_by_scene("PRODUCT_INTRO")
        self.assertTrue(any(t.track_id == "track_fashion_upbeat" for t in intro_tracks))

        flash_sale_tracks = self.library.get_tracks_by_scene("FLASH_SALE")
        self.assertTrue(any(t.track_id == "track_flash_sale_urgent" for t in flash_sale_tracks))

        tryon_tracks = self.library.get_tracks_by_scene("TRYON")
        self.assertTrue(any(t.track_id == "track_chill_acoustic" for t in tryon_tracks))

    def test_add_custom_track(self):
        """Adding new custom track to library."""
        custom = MusicTrack(
            track_id="custom_track_01",
            title="Summer Vibe",
            category="Tech",
            mood="Playful",
            energy_level=3,
            bpm=110,
            duration_s=150.0,
        )
        self.library.add_track(custom)
        retrieved = self.library.get_track("custom_track_01")
        self.assertEqual(retrieved.title, "Summer Vibe")


class TestMusicEngine(unittest.TestCase):
    """Test MusicEngine scene-based audio policy and playback transitions."""

    def setUp(self):
        self.engine = MusicEngine()

    def test_scene_based_audio_policy_switching(self):
        """Setting different scenes applies the correct track, energy, and volume profile."""
        # 1. Product Intro (Energy 4, Volume 0.25)
        track_intro = self.engine.set_scene("PRODUCT_INTRO")
        self.assertEqual(track_intro.track_id, "track_fashion_upbeat")
        self.assertEqual(self.engine.current_scene, "PRODUCT_INTRO")
        self.assertEqual(self.engine.current_volume, 0.25)
        self.assertTrue(self.engine.is_playing)

        # 2. Flash Sale (Energy 5, Volume 0.28)
        track_flash = self.engine.set_scene("FLASH_SALE")
        self.assertEqual(track_flash.track_id, "track_flash_sale_urgent")
        self.assertEqual(self.engine.current_scene, "FLASH_SALE")
        self.assertEqual(self.engine.current_volume, 0.28)

        # 3. MC Interaction (Energy 2, Volume 0.12)
        track_mc = self.engine.set_scene("MC_INTERACTION")
        self.assertEqual(track_mc.track_id, "track_luxury_ambient")
        self.assertEqual(self.engine.current_scene, "MC_INTERACTION")
        self.assertEqual(self.engine.current_volume, 0.12)

        # 4. Product Showcase (Energy 2, Volume 0.18)
        track_showcase = self.engine.set_scene("PRODUCT_SHOWCASE")
        self.assertEqual(track_showcase.track_id, "track_chill_acoustic")
        self.assertEqual(self.engine.current_volume, 0.18)

    def test_playback_controls_and_crossfade(self):
        """Test play, pause, resume, crossfade, and get_status."""
        self.engine.play_track("track_fashion_upbeat")
        self.assertTrue(self.engine.is_playing)
        self.assertEqual(self.engine.current_track.track_id, "track_fashion_upbeat")

        self.engine.pause()
        self.assertFalse(self.engine.is_playing)

        self.engine.resume()
        self.assertTrue(self.engine.is_playing)

        # Crossfade to acoustic
        self.engine.crossfade_to("track_chill_acoustic", duration_s=1.0)
        self.assertTrue(self.engine.is_crossfading)
        self.assertEqual(self.engine.current_track.track_id, "track_chill_acoustic")

        status = self.engine.get_status()
        self.assertEqual(status["current_track_id"], "track_chill_acoustic")
        self.assertEqual(status["is_playing"], True)
        self.assertEqual(status["license"], "ROYALTY_FREE")


if __name__ == "__main__":
    unittest.main()
