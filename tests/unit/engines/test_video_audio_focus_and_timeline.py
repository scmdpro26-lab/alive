"""
Unit tests for VideoClip audio metadata, TimelineSegment breathing intervals,
and TimelineEngine Video Audio Focus arbitration.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import AudioBusType, AudioPriority, AudioFocusState
from autolive.engines.video_manager import VideoClip, VideoManager, BRollLayout
from autolive.engines.timeline_engine import TimelineSegment, TimelineEngine
from autolive.director.audio_director import AudioDirector
from autolive.engines.music_library import MusicEngine, MusicLibrary


class MockGateway:
    def __init__(self):
        self.submitted_actions = []

    async def submit_and_execute(self, action):
        self.submitted_actions.append(action)
        return True


class TestVideoClipAudioMetadata(unittest.TestCase):
    """Test audio metadata on VideoClip and VideoManager samples."""

    def setUp(self):
        self.video_mgr = VideoManager()

    def test_default_sample_clips_audio_metadata(self):
        """Verify seeded sample video clips have correct speech and audio level metadata."""
        clip_closeup = self.video_mgr.get_clip("clip_polo_closeup")
        self.assertIsNotNone(clip_closeup)
        self.assertTrue(clip_closeup.has_speech)
        self.assertEqual(clip_closeup.audio_level, 0.85)
        self.assertTrue(clip_closeup.is_primary_narration)

        clip_tryon = self.video_mgr.get_clip("clip_polo_tryon")
        self.assertIsNotNone(clip_tryon)
        self.assertTrue(clip_tryon.has_speech)
        self.assertEqual(clip_tryon.audio_level, 0.85)
        self.assertTrue(clip_tryon.is_primary_narration)

        clip_jean = self.video_mgr.get_clip("clip_jean_elastic")
        self.assertIsNotNone(clip_jean)
        self.assertFalse(clip_jean.has_speech)
        self.assertEqual(clip_jean.audio_level, 0.40)
        self.assertFalse(clip_jean.is_primary_narration)

    def test_trim_clip_preserves_audio_metadata(self):
        """Trimming a clip retains its speech and level attributes."""
        trimmed = self.video_mgr.trim_clip("clip_jean_elastic", start_s=1.0, end_s=4.0)
        self.assertIsNotNone(trimmed)
        self.assertFalse(trimmed.has_speech)
        self.assertEqual(trimmed.audio_level, 0.40)
        self.assertFalse(trimmed.is_primary_narration)
        self.assertEqual(trimmed.effective_duration, 3.0)


class TestTimelineSegmentBreathingIntervals(unittest.TestCase):
    """Test TimelineSegment audio properties and breathing intervals."""

    def test_timeline_segment_defaults(self):
        segment = TimelineSegment(
            segment_id="seg_01",
            title="Giới Thiệu Áo Polo",
            script_text="Chào các bạn...",
            duration_s=4.0,
        )
        self.assertTrue(segment.has_video_speech)
        self.assertEqual(segment.pause_after_segment_s, 1.5)

    def test_custom_breathing_interval(self):
        segment = TimelineSegment(
            segment_id="seg_02",
            title="Soi Chất Vải",
            script_text="Chất liệu cotton co giãn...",
            duration_s=5.0,
            has_video_speech=False,
            pause_after_segment_s=3.0,
        )
        self.assertFalse(segment.has_video_speech)
        self.assertEqual(segment.pause_after_segment_s, 3.0)


class TestTimelineEngineVideoAudioFocus(unittest.IsolatedAsyncioTestCase):
    """Test TimelineEngine video audio focus registration and breathing pauses."""

    async def test_timeline_engine_requests_and_releases_video_focus(self):
        gateway = MockGateway()
        audio_director = AudioDirector()
        music_engine = MusicEngine()
        video_manager = VideoManager()

        timeline = TimelineEngine(
            gateway=gateway,
            audio_director=audio_director,
            music_engine=music_engine,
            video_manager=video_manager,
        )

        segment = TimelineSegment(
            segment_id="seg_test_video",
            title="Video Thuyết Minh",
            script_text="Xin chào các bác...",
            duration_s=0.05,
            video_clip_id="clip_polo_closeup",
            obs_scene_name="PRODUCT_SHOWCASE",
            pause_after_segment_s=0.05,
        )
        timeline.set_segments([segment])

        # Allow timeline loop to execute first step
        await asyncio.sleep(0.04)

        # During playback: Video focus should be active
        telemetry = audio_director.get_telemetry()
        # Either active or recently logged video focus
        recent_logs = [l["bus"] for l in telemetry["recent_logs"]]
        self.assertIn("VIDEO", recent_logs)
        self.assertEqual(music_engine.current_scene, "PRODUCT_SHOWCASE")

        # Let segment finish + breathing pause pass
        await asyncio.sleep(0.20)
        timeline.stop()

        # Single-Narration: When video has speech, no duplicate TTS action is submitted to gateway
        self.assertEqual(len(gateway.submitted_actions), 0)

        # Now test with has_video_speech=False: MC TTS is submitted
        segment_mc_only = TimelineSegment(
            segment_id="seg_test_mc",
            title="MC Thuyết Minh",
            script_text="MC đọc thuyết minh tự động...",
            duration_s=0.05,
            has_video_speech=False,
            pause_after_segment_s=0.05,
        )
        timeline.set_segments([segment_mc_only])
        await asyncio.sleep(0.04)
        timeline.stop()
        self.assertGreaterEqual(len(gateway.submitted_actions), 1)


if __name__ == "__main__":
    unittest.main()
