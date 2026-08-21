"""
Unit tests for Adaptive Virtual-Window Video Controller (AVW-VC).
Verifies VideoWindow dataclass, VideoClip multi-window cycle rotation (3s -> 5s -> 10s),
backward compatibility fallback, and TimelineEngine virtual window arbitration.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import AudioBusType, AudioPriority, AudioFocusState
from autolive.engines.video_manager import VideoClip, VideoManager, VideoWindow, BRollLayout
from autolive.engines.timeline_engine import TimelineSegment, TimelineEngine
from autolive.director.audio_director import AudioDirector


class MockGateway:
    def __init__(self):
        self.submitted_actions = []

    async def submit_and_execute(self, action):
        self.submitted_actions.append(action)
        return True


class TestVideoWindowDataClass(unittest.TestCase):
    """Test VideoWindow creation, duration calculations and dictionary serialization."""

    def test_video_window_properties(self):
        win = VideoWindow(
            window_id="hook_3s",
            name="Hook chớp nhoáng 3s",
            start_s=0.0,
            end_s=3.0,
            has_speech=True,
        )
        self.assertEqual(win.window_id, "hook_3s")
        self.assertEqual(win.duration_s, 3.0)
        self.assertTrue(win.has_speech)

        d = win.to_dict()
        self.assertEqual(d["window_id"], "hook_3s")
        self.assertEqual(d["start_s"], 0.0)
        self.assertEqual(d["end_s"], 3.0)
        self.assertEqual(d["duration_s"], 3.0)
        self.assertTrue(d["has_speech"])

    def test_zero_or_negative_duration_clamp(self):
        win = VideoWindow(
            window_id="invalid",
            name="Invalid Range",
            start_s=5.0,
            end_s=5.0,
        )
        self.assertGreaterEqual(win.duration_s, 0.1)


class TestVideoClipWindowCycles(unittest.TestCase):
    """Test VideoClip virtual window cycle rotation (3s -> 5s -> 10s) and backward compatibility."""

    def setUp(self):
        self.video_mgr = VideoManager()

    def test_seeded_polo_closeup_windows(self):
        clip = self.video_mgr.get_clip("clip_polo_closeup")
        self.assertIsNotNone(clip)
        self.assertEqual(len(clip.windows), 3)

        # Cycle 0: Window 1 (3s hook)
        w0 = clip.get_window_by_cycle(0)
        self.assertEqual(w0.window_id, "hook_3s")
        self.assertEqual(w0.start_s, 0.0)
        self.assertEqual(w0.end_s, 3.0)
        self.assertEqual(w0.duration_s, 3.0)

        # Cycle 1: Window 2 (5s feature)
        w1 = clip.get_window_by_cycle(1)
        self.assertEqual(w1.window_id, "feature_5s")
        self.assertEqual(w1.start_s, 2.5)
        self.assertEqual(w1.end_s, 7.5)
        self.assertEqual(w1.duration_s, 5.0)

        # Cycle 2: Window 3 (10s full)
        w2 = clip.get_window_by_cycle(2)
        self.assertEqual(w2.window_id, "full_10s")
        self.assertEqual(w2.start_s, 0.0)
        self.assertEqual(w2.end_s, 10.0)
        self.assertEqual(w2.duration_s, 10.0)

        # Cycle 3: Wraps back to Window 1
        w3 = clip.get_window_by_cycle(3)
        self.assertEqual(w3.window_id, "hook_3s")
        self.assertEqual(w3.duration_s, 3.0)

    def test_clip_without_windows_fallback(self):
        """When a clip has no explicit windows, get_window_by_cycle falls back to full clip window."""
        clip_plain = VideoClip(
            clip_id="clip_plain",
            name="Plain Clip",
            file_path="/assets/videos/plain.mp4",
            duration_s=8.0,
            start_offset_s=1.0,
            end_offset_s=7.0,
            has_speech=False,
        )
        self.assertEqual(len(clip_plain.windows), 0)

        win = clip_plain.get_window_by_cycle(0)
        self.assertEqual(win.window_id, "default_full")
        self.assertEqual(win.start_s, 1.0)
        self.assertEqual(win.end_s, 7.0)
        self.assertEqual(win.duration_s, 6.0)
        self.assertFalse(win.has_speech)


class TestTimelineEngineVirtualWindowArbitration(unittest.IsolatedAsyncioTestCase):
    """Test TimelineEngine arbitration using virtual window durations."""

    async def test_timeline_engine_uses_virtual_window_duration(self):
        gateway = MockGateway()
        audio_director = AudioDirector()
        video_mgr = VideoManager()

        timeline = TimelineEngine(
            gateway=gateway,
            audio_director=audio_director,
            video_manager=video_mgr,
        )

        win_3s = VideoWindow(
            window_id="hook_3s",
            name="Hook 3s",
            start_s=0.0,
            end_s=0.05,  # Shortened for fast unit test
            has_speech=True,
        )

        segment = TimelineSegment(
            segment_id="seg_avw_test",
            title="AVW Test Segment",
            script_text="Test virtual window...",
            duration_s=10.0,  # Full clip duration
            video_clip_id="clip_polo_closeup",
            video_window=win_3s,
            pause_after_segment_s=0.02,
        )

        timeline.set_segments([segment])
        await asyncio.sleep(0.04)

        telemetry = audio_director.get_telemetry()
        recent_logs = [l["bus"] for l in telemetry["recent_logs"]]
        self.assertIn("VIDEO", recent_logs)

        # Single-Narration: no TTS action submitted
        self.assertEqual(len(gateway.submitted_actions), 0)
        timeline.stop()


if __name__ == "__main__":
    unittest.main()
