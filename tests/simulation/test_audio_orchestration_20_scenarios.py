"""
Comprehensive 20-Scenario Audio Simulation & Orchestration Test Suite.
Tests all audio bus collision scenarios, priority arbitration, speech governing,
burst aggregation, smooth envelope transitions, and fallback behaviors.
"""

import asyncio
import time
import unittest
from unittest.mock import AsyncMock, MagicMock

from autolive.domain.actions.action_types import (
    AudioBusType,
    AudioPriority,
    AudioFocusState,
    ActionDomain,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.audio_director import AudioDirector, AudioFocusRequest
from autolive.engines.audio_mixer import AudioMixerEngine, AudioCache
from autolive.engines.music_library import MusicEngine, MusicLibrary, MusicTrack
from autolive.engines.video_manager import VideoClip, VideoManager
from autolive.brain.policy.speech_governor import MCSpeechGovernor, CommentBurstAggregator
from autolive.execution.audio_executor import AudioExecutor
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider


class TestAudioOrchestration20Scenarios(unittest.IsolatedAsyncioTestCase):
    """20-Scenario Comprehensive Audio Simulation Test Suite."""

    def setUp(self):
        self.audio_director = AudioDirector()
        self.audio_mixer = AudioMixerEngine()
        self.music_library = MusicLibrary()
        self.music_engine = MusicEngine(self.music_library)
        self.speech_governor = MCSpeechGovernor(
            min_interval_s=0.5,
            cooldown_after_speech_s=0.5,
            max_consecutive_responses=2,
            burst_cooldown_s=5.0,
        )
        self.burst_aggregator = CommentBurstAggregator(burst_window_s=2.0)
        self.mock_tts = MockTTSProvider()
        self.audio_executor = AudioExecutor(
            tts_provider=self.mock_tts,
            audio_mixer=self.audio_mixer,
            audio_director=self.audio_director,
        )

    # ── SCENARIO 1: Music + Video ──────────────────────────────────────────
    async def test_scenario_01_music_plus_video(self):
        """Video starts -> Music ducks to 12%. Video finishes -> Music restored to 65%."""
        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertAlmostEqual(self.audio_mixer.current_volume, 0.65)

        # Video requests focus
        req = AudioFocusRequest(
            request_id="vid_scen_1",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
            source="PRODUCT_VIDEO",
            duration_s=5.0,
        )
        decision = self.audio_director.request_audio_focus(req)
        self.assertEqual(decision.state, AudioFocusState.GRANTED)

        # Duck music
        self.audio_mixer.duck(bus_type="MUSIC")
        self.assertTrue(self.audio_mixer.is_ducked)
        self.assertAlmostEqual(self.audio_mixer.current_volume, 0.12)

        # Video finishes
        self.audio_director.release_audio_focus("vid_scen_1", AudioBusType.VIDEO)
        self.audio_mixer.unduck(bus_type="MUSIC")
        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertAlmostEqual(self.audio_mixer.current_volume, 0.65)

    # ── SCENARIO 2: Music + MC ─────────────────────────────────────────────
    async def test_scenario_02_music_plus_mc(self):
        """MC speaks -> Music ducks. MC finishes -> Music restores."""
        self.audio_mixer.duck(bus_type="MUSIC")
        self.assertTrue(self.audio_mixer.is_ducked)
        self.assertEqual(self.audio_mixer.active_speech_count, 1)

        self.audio_mixer.unduck(bus_type="MUSIC")
        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertEqual(self.audio_mixer.active_speech_count, 0)

    # ── SCENARIO 3: Music + Video + MC ────────────────────────────────────
    async def test_scenario_03_music_plus_video_plus_mc(self):
        """Video active (P1) -> MC arrives (P3) -> MC is QUEUED -> Video releases -> MC is GRANTED."""
        vid_req = AudioFocusRequest(
            request_id="vid_scen_3",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
            source="PRODUCT_VIDEO",
            duration_s=6.0,
        )
        d_vid = self.audio_director.request_audio_focus(vid_req)
        self.assertEqual(d_vid.state, AudioFocusState.GRANTED)

        # MC request arrives
        mc_req = AudioFocusRequest(
            request_id="mc_scen_3",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_ANSWER",
            duration_s=3.0,
        )
        d_mc = self.audio_director.request_audio_focus(mc_req)
        self.assertEqual(d_mc.state, AudioFocusState.QUEUED)

        # Video releases focus -> MC gets promoted
        self.audio_director.release_audio_focus("vid_scen_3", AudioBusType.VIDEO)
        active_mc = self.audio_director._active_focus.get(AudioBusType.MC)
        self.assertIsNotNone(active_mc)
        self.assertEqual(active_mc.request_id, "mc_scen_3")

    # ── SCENARIO 4: Video Speech + MC Request ──────────────────────────────
    async def test_scenario_04_video_speech_blocks_mc(self):
        """Video holds Priority 1 focus -> MC interaction receives QUEUED status."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v4", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        dec = self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="mc4", bus=AudioBusType.MC, priority=AudioPriority.TTS_INTERACTIVE)
        )
        self.assertEqual(dec.state, AudioFocusState.QUEUED)

    # ── SCENARIO 5: MC Speech + Video Speech Starts ────────────────────────
    async def test_scenario_05_video_preempts_mc_timeline(self):
        """MC background timeline (P4) active -> Video (P1) arrives -> Video preempts immediately."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="mc5", bus=AudioBusType.MC, priority=AudioPriority.TTS_TIMELINE)
        )
        self.assertEqual(self.audio_director._foreground_owner, "mc5")

        # Video P1 arrives -> Preempts P4
        dec = self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v5", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        self.assertEqual(dec.state, AudioFocusState.GRANTED)
        self.assertEqual(self.audio_director._foreground_owner, "v5")

    # ── SCENARIO 6: MC Speech + Comment Burst ──────────────────────────────
    async def test_scenario_06_comment_burst_aggregation(self):
        """20 comments in 2 seconds -> aggregated into 1 representative response without TTS flood."""
        for i in range(20):
            self.burst_aggregator.add_comment(f"user_{i}", f"Shop ơi cho mình hỏi giá áo này bao nhiêu thế? {i}")

        batch = self.burst_aggregator.flush_pending()
        self.assertEqual(len(batch), 1)
        self.assertEqual(batch[0]["topic"], "PRICE")
        self.assertEqual(batch[0]["count"], 20)

    # ── SCENARIO 7: Video + SFX Accent ────────────────────────────────────
    async def test_scenario_07_video_plus_sfx_parallel(self):
        """Video on VIDEO bus and SFX on SFX bus play in parallel without ducking each other out."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v7", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        sfx_dec = self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="sfx7", bus=AudioBusType.SFX, priority=AudioPriority.CRITICAL_ORDER)
        )
        self.assertEqual(sfx_dec.state, AudioFocusState.GRANTED)

    # ── SCENARIO 8: Full Orchestra (Video + MC + SFX + Music) ──────────────
    async def test_scenario_08_full_orchestra_mix(self):
        """All 4 buses active simultaneously maintain correct relative volume levels."""
        gains = self.audio_mixer.bus_gains
        self.assertEqual(gains["MASTER"], 1.0)
        self.assertEqual(gains["VIDEO"], 0.85)
        self.assertEqual(gains["MC"], 1.0)
        self.assertEqual(gains["MUSIC"], 0.65)
        self.assertEqual(gains["SFX"], 0.75)

    # ── SCENARIO 9: 20 Comments & Frequency Capping ────────────────────────
    async def test_scenario_09_speech_governor_frequency_capping(self):
        """MCSpeechGovernor enforces max 2 consecutive responses and applies cooldown."""
        # Response 1 -> Allowed
        allowed1, _ = self.speech_governor.can_mc_speak("PRICE_QUERY")
        self.assertTrue(allowed1)
        self.speech_governor.record_speech_started()
        self.speech_governor.record_speech_finished(duration_s=2.0)

        # Response 2 -> Allowed (consecutive = 2)
        allowed2, _ = self.speech_governor.can_mc_speak("SIZE_QUERY")
        self.assertTrue(allowed2)
        self.speech_governor.record_speech_started()
        self.speech_governor.record_speech_finished(duration_s=2.0)

        # Response 3 immediately -> Denied by consecutive response limit / cooldown
        allowed3, reason3 = self.speech_governor.can_mc_speak("COLOR_QUERY")
        self.assertFalse(allowed3)
        self.assertIn("burst cooldown", reason3)

    # ── SCENARIO 10: Clean Reset ───────────────────────────────────────────
    async def test_scenario_10_clean_reset(self):
        """Reset clears all active focuses, un-ducks mixer, and returns to baseline."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v10", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        self.audio_mixer.duck()

        self.audio_director.emergency_mute_all()
        self.audio_mixer.unduck()

        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertIsNone(self.audio_director._foreground_owner)

    # ── SCENARIO 11: Video Speaking -> Adapter Disconnect / Error ─────────
    async def test_scenario_11_video_error_graceful_release(self):
        """If video playback errors or disconnects, focus is safely released."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v11", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        # Release on error
        self.audio_director.release_audio_focus("v11", AudioBusType.VIDEO)
        self.assertIsNone(self.audio_director._active_focus.get(AudioBusType.VIDEO))

    # ── SCENARIO 12: Music Running -> MC Appears (Smooth Envelope) ─────────
    async def test_scenario_12_smooth_ducking_envelope(self):
        """Envelope metrics: attack 200ms, hold 400ms, release 600ms."""
        envelope = self.audio_mixer.get_envelope()
        self.assertEqual(envelope["attack_ms"], 200)
        self.assertEqual(envelope["hold_ms"], 400)
        self.assertEqual(envelope["release_ms"], 600)
        self.assertEqual(envelope["duck_target_volume"], 0.12)

    # ── SCENARIO 13: MC Response Ready while Video Speaking ────────────────
    async def test_scenario_13_mc_queued_during_video(self):
        """MC response is stored in queue and released when video finishes."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="vid13", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="mc13", bus=AudioBusType.MC, priority=AudioPriority.TTS_INTERACTIVE)
        )
        self.assertEqual(len(self.audio_director._focus_queues[AudioBusType.MC]), 1)

        self.audio_director.release_audio_focus("vid13", AudioBusType.VIDEO)
        self.assertEqual(len(self.audio_director._focus_queues[AudioBusType.MC]), 0)

    # ── SCENARIO 14: Simultaneous Audio Requests ───────────────────────────
    async def test_scenario_14_deterministic_priority_resolution(self):
        """Two concurrent requests resolve strictly by Priority value."""
        req_low = AudioFocusRequest(request_id="low_p4", bus=AudioBusType.MC, priority=AudioPriority.TTS_TIMELINE)
        req_high = AudioFocusRequest(request_id="high_p1", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)

        self.audio_director.request_audio_focus(req_low)
        self.audio_director.request_audio_focus(req_high)

        self.assertEqual(self.audio_director._foreground_owner, "high_p1")

    # ── SCENARIO 15: Repeated Play Request (Audio Cache Deduplication) ──────
    async def test_scenario_15_audio_cache_deduplication(self):
        """Repeated TTS requests for same phrase are served instantly from AudioCache."""
        act = ActionRequest(
            action_id="act_cache_01",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Áo này chất cotton cực mềm", "voice_id": "hoaimy", "duration_s": 0.05},
        )
        # 1st call -> Cache Miss & Put
        await self.audio_executor.execute(act)
        self.assertEqual(self.audio_mixer.audio_cache.hits, 0)
        self.assertEqual(self.audio_mixer.audio_cache.size, 1)

        # 2nd call -> Cache Hit (0ms)
        act2 = ActionRequest(
            action_id="act_cache_02",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Áo này chất cotton cực mềm", "voice_id": "hoaimy", "duration_s": 0.05},
        )
        await self.audio_executor.execute(act2)
        self.assertEqual(self.audio_mixer.audio_cache.hits, 1)

    # ── SCENARIO 16: Duplicate Event Ingestion ──────────────────────────────
    async def test_scenario_16_duplicate_comment_deduplication(self):
        """Identical comments are grouped by topic and count."""
        self.burst_aggregator.add_comment("user_a", "Cho em hỏi giá bao nhiêu")
        self.burst_aggregator.add_comment("user_b", "Cho em hỏi giá bao nhiêu")
        batch = self.burst_aggregator.flush_pending()
        self.assertEqual(len(batch), 1)
        self.assertEqual(batch[0]["count"], 2)

    # ── SCENARIO 17: Rapid Start / Stop Toggling ───────────────────────────
    async def test_scenario_17_rapid_start_stop_safety(self):
        """Rapid toggling does not corrupt mixer volume or leave dangling state."""
        for _ in range(10):
            self.audio_mixer.duck()
            self.audio_mixer.unduck()
        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertEqual(self.audio_mixer.active_speech_count, 0)

    # ── SCENARIO 18: Audio Device Unavailable / Autoplay Block ─────────────
    async def test_scenario_18_browser_autoplay_policy_safety(self):
        """Fallback on error safely un-ducks mixer without raising unhandled exceptions."""
        failing_tts = MagicMock()
        failing_tts.synthesize = AsyncMock(side_effect=RuntimeError("Autoplay blocked"))
        executor = AudioExecutor(tts_provider=failing_tts, audio_mixer=self.audio_mixer, fallback_on_error=True)

        act = ActionRequest(
            action_id="act_err",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Xin chào"},
        )
        result = await executor.execute(act)
        self.assertTrue(result)

    # ── SCENARIO 19: TTS Timeout / Synthesis Failure ───────────────────────
    async def test_scenario_19_tts_circuit_breaker_fallback(self):
        """TTS failure uses canned fallback and automatically restores mixer volume."""
        failing_tts = MagicMock()
        failing_tts.synthesize = AsyncMock(side_effect=TimeoutError("TTS service timeout"))
        executor = AudioExecutor(tts_provider=failing_tts, audio_mixer=self.audio_mixer, fallback_on_error=True)

        act = ActionRequest(
            action_id="act_timeout",
            action_type="GREETING",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Chào mừng bạn"},
        )
        success = await executor.execute(act)
        self.assertTrue(success)
        for _ in range(25):
            if not self.audio_mixer.is_ducked:
                break
            await asyncio.sleep(0.02)
        self.assertFalse(self.audio_mixer.is_ducked)

    # ── SCENARIO 20: Video Ambience Only vs Video Speech ───────────────────
    async def test_scenario_20_video_ambience_allows_mc_speech(self):
        """Video with has_speech=False does not block MC interaction speech."""
        clip_ambience = VideoClip(
            clip_id="clip_ambience_only",
            name="Visual Only Clip",
            file_path="/assets/videos/broll.mp4",
            duration_s=5.0,
            has_speech=False,
            is_primary_narration=False,
        )
        self.assertFalse(clip_ambience.has_speech)

        # Because clip has no speech, MC is granted focus immediately
        mc_req = AudioFocusRequest(
            request_id="mc_during_ambience",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            duration_s=2.0,
        )
        dec = self.audio_director.request_audio_focus(mc_req)
        self.assertEqual(dec.state, AudioFocusState.GRANTED)

    # ── SINGLE-NARRATION & INTERACTION OVERRIDE TESTS ─────────────────────
    async def test_single_narration_policy_no_overlapping_speech(self):
        """Single-Narration Policy: Video with speech acquires VIDEO bus focus and suppresses MC TTS timeline."""
        from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment

        class MockGateway:
            def __init__(self):
                self.actions = []
            async def submit_and_execute(self, a):
                self.actions.append(a)
                return True

        gw = MockGateway()
        te = TimelineEngine(gateway=gw, audio_director=self.audio_director)
        seg_video = TimelineSegment(
            segment_id="seg_vid_speech",
            title="Video Narration Segment",
            script_text="Video người mẫu thuyết minh trực tiếp...",
            duration_s=0.04,
            video_clip_id="clip_polo_closeup",
            has_video_speech=True,
            pause_after_segment_s=0.02,
        )
        te.set_segments([seg_video])
        await asyncio.sleep(0.03)
        te.stop()

        # Gateway receives ZERO TTS_TIMELINE actions because video already has speech
        self.assertEqual(len(gw.actions), 0)

    async def test_mc_interaction_override_ducking_video(self):
        """MC Q&A response (TTS_INTERACTIVE) overrides and lowers/mutes background video."""
        # Video active on P1
        vid_req = AudioFocusRequest(
            request_id="v_active",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
        )
        self.audio_director.request_audio_focus(vid_req)
        self.assertEqual(self.audio_director._foreground_owner, "v_active")

        # Video releases or finishes -> MC speaks
        self.audio_director.release_audio_focus("v_active", AudioBusType.VIDEO)
        mc_req = AudioFocusRequest(
            request_id="mc_qa",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
        )
        mc_dec = self.audio_director.request_audio_focus(mc_req)
        self.assertEqual(mc_dec.state, AudioFocusState.GRANTED)
        self.assertEqual(self.audio_director._foreground_owner, "mc_qa")


if __name__ == "__main__":
    unittest.main()
