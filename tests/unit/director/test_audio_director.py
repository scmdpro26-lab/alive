"""
Unit tests for AudioDirector and Central Audio Orchestration Engine.
Tests enums, bus arbitration, priority preemption, ducking envelopes, telemetry, and LiveDirector integration.
"""

import time
import unittest
from autolive.domain.actions.action_types import (
    AudioBusType,
    AudioFocusState,
    AudioPriority,
    ActionDomain,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.audio_director import (
    AudioDirector,
    AudioFocusRequest,
    AudioFocusDecision,
)
from autolive.director.director import LiveDirector


class TestAudioEnums(unittest.TestCase):
    """Test audio domain enums and priority rankings."""

    def test_audio_bus_types(self):
        self.assertEqual(AudioBusType.VIDEO.value, "VIDEO")
        self.assertEqual(AudioBusType.MC.value, "MC")
        self.assertEqual(AudioBusType.MUSIC.value, "MUSIC")
        self.assertEqual(AudioBusType.SFX.value, "SFX")
        self.assertEqual(AudioBusType.AMBIENT.value, "AMBIENT")
        self.assertEqual(AudioBusType.MASTER.value, "MASTER")

    def test_audio_focus_states(self):
        states = {s.value for s in AudioFocusState}
        self.assertEqual(
            states,
            {"GRANTED", "QUEUED", "DUCKED", "PREEMPTED", "DENIED", "RELEASED"},
        )

    def test_audio_priority_rankings(self):
        self.assertEqual(int(AudioPriority.EMERGENCY), 0)
        self.assertEqual(int(AudioPriority.CRITICAL_ORDER), 1)
        self.assertEqual(int(AudioPriority.VIDEO_SPEECH), 1)
        self.assertEqual(int(AudioPriority.MAJOR_GIFT), 2)
        self.assertEqual(int(AudioPriority.TTS_INTERACTIVE), 3)
        self.assertEqual(int(AudioPriority.TTS_TIMELINE), 4)
        self.assertEqual(int(AudioPriority.SOCIAL_CHIME), 5)
        self.assertEqual(int(AudioPriority.LIKE_EFFECT), 6)
        self.assertEqual(int(AudioPriority.BGM_ATMOSPHERE), 8)
        self.assertEqual(int(AudioPriority.BGM_DUCK), 10)

        # Ensure priority ordering invariant (lower integer = higher priority)
        self.assertLess(AudioPriority.EMERGENCY, AudioPriority.CRITICAL_ORDER)
        self.assertLess(AudioPriority.CRITICAL_ORDER, AudioPriority.MAJOR_GIFT)
        self.assertLess(AudioPriority.MAJOR_GIFT, AudioPriority.TTS_INTERACTIVE)
        self.assertLess(AudioPriority.TTS_INTERACTIVE, AudioPriority.TTS_TIMELINE)
        self.assertLess(AudioPriority.TTS_TIMELINE, AudioPriority.SOCIAL_CHIME)
        self.assertLess(AudioPriority.SOCIAL_CHIME, AudioPriority.LIKE_EFFECT)


class TestAudioDirectorArbitration(unittest.TestCase):
    """Test multi-bus arbitration and ducking rules in AudioDirector."""

    def setUp(self):
        self.director = AudioDirector()

    def test_idle_bus_acquisition_and_ducking(self):
        """Requesting focus on an idle MC bus grants focus and ducks BGM."""
        req = AudioFocusRequest(
            request_id="mc_001",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            is_speech=True,
        )
        decision = self.director.request_audio_focus(req)

        self.assertEqual(decision.state, AudioFocusState.GRANTED)
        self.assertEqual(decision.foreground_owner, "mc_001")
        # Speech active -> Music is ducked to 0.12, SFX to 0.40, MC is nominal 1.00
        self.assertEqual(decision.bus_volumes["MUSIC"], 0.12)
        self.assertEqual(decision.bus_volumes["SFX"], 0.40)
        self.assertEqual(decision.bus_volumes["MC"], 1.00)

    def test_video_speech_priority_over_mc(self):
        """Video Speech owns foreground; subsequent MC speech must be QUEUED or DENIED."""
        video_req = AudioFocusRequest(
            request_id="video_001",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
            source="PRODUCT_VIDEO",
            is_speech=True,
        )
        dec_video = self.director.request_audio_focus(video_req)
        self.assertEqual(dec_video.state, AudioFocusState.GRANTED)
        self.assertEqual(dec_video.foreground_owner, "video_001")
        self.assertEqual(dec_video.bus_volumes["MC"], 0.0)

        # MC tries to speak (resumable)
        mc_req = AudioFocusRequest(
            request_id="mc_002",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            is_speech=True,
            resumable=True,
        )
        dec_mc = self.director.request_audio_focus(mc_req)
        self.assertEqual(dec_mc.state, AudioFocusState.QUEUED)

        # Non-resumable MC request is DENIED
        mc_req_non_resumable = AudioFocusRequest(
            request_id="mc_003",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            is_speech=True,
            resumable=False,
        )
        dec_mc_denied = self.director.request_audio_focus(mc_req_non_resumable)
        self.assertEqual(dec_mc_denied.state, AudioFocusState.DENIED)

    def test_priority_preemption_on_same_bus(self):
        """Higher priority request preempts lower priority active request on the same bus."""
        timeline_req = AudioFocusRequest(
            request_id="mc_timeline",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_TIMELINE,
            source="MC_AI",
            resumable=True,
        )
        self.director.request_audio_focus(timeline_req)

        # Higher priority interactive reply arrives
        interactive_req = AudioFocusRequest(
            request_id="mc_interactive",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            resumable=True,
        )
        dec = self.director.request_audio_focus(interactive_req)

        self.assertEqual(dec.state, AudioFocusState.PREEMPTED)
        self.assertEqual(dec.preempted_request_id, "mc_timeline")
        self.assertEqual(dec.foreground_owner, "mc_interactive")

    def test_release_and_automatic_queue_resumption(self):
        """Releasing focus pops next request from queue and restores unducked volumes when idle."""
        # 1. Start Video speech
        video_req = AudioFocusRequest(
            request_id="video_main",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
            source="PRODUCT_VIDEO",
            is_speech=True,
        )
        self.director.request_audio_focus(video_req)

        # 2. Queue MC speech
        mc_req = AudioFocusRequest(
            request_id="mc_comment",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            is_speech=True,
            resumable=True,
        )
        self.director.request_audio_focus(mc_req)

        # 3. Video finishes -> MC is automatically resumed
        resumed_dec = self.director.release_audio_focus("video_main", AudioBusType.VIDEO)
        self.assertIsNotNone(resumed_dec)
        self.assertEqual(resumed_dec.request_id, "mc_comment")
        self.assertEqual(resumed_dec.state, AudioFocusState.GRANTED)
        self.assertEqual(resumed_dec.foreground_owner, "mc_comment")
        self.assertEqual(resumed_dec.bus_volumes["MC"], 1.0)
        self.assertEqual(resumed_dec.bus_volumes["MUSIC"], 0.12)

        # 4. MC finishes -> All speech ends -> BGM & SFX restored to nominal
        final_dec = self.director.release_audio_focus("mc_comment", AudioBusType.MC)
        self.assertIsNone(final_dec)
        telemetry = self.director.get_telemetry()
        self.assertIsNone(telemetry["foreground_owner"])
        self.assertEqual(telemetry["bus_volumes"]["MUSIC"], 0.65)
        self.assertEqual(telemetry["bus_volumes"]["SFX"], 0.75)

    def test_emergency_mute_all(self):
        """Emergency mute clears all active focus, queues, and resets volumes."""
        self.director.request_audio_focus(
            AudioFocusRequest("req_1", AudioBusType.VIDEO, AudioPriority.VIDEO_SPEECH, "VIDEO")
        )
        self.director.request_audio_focus(
            AudioFocusRequest("req_2", AudioBusType.MC, AudioPriority.TTS_INTERACTIVE, "MC", resumable=True)
        )
        self.director.request_audio_focus(
            AudioFocusRequest("req_3", AudioBusType.SFX, AudioPriority.CRITICAL_ORDER, "SFX")
        )

        cancelled = self.director.emergency_mute_all()
        self.assertIn("req_1", cancelled)
        self.assertIn("req_2", cancelled)
        self.assertIn("req_3", cancelled)

        telemetry = self.director.get_telemetry()
        self.assertIsNone(telemetry["foreground_owner"])
        self.assertEqual(len(telemetry["active_buses"]), 0)
        self.assertEqual(all(s == 0 for s in telemetry["queue_sizes"].values()), True)
        self.assertEqual(telemetry["bus_volumes"]["MUSIC"], 0.65)

    def test_telemetry_and_listeners(self):
        """Audit logging, listeners, and telemetry reporting."""
        events = []
        self.director.add_focus_listener(lambda d: events.append(d.request_id))

        req = AudioFocusRequest(
            request_id="sfx_01",
            bus=AudioBusType.SFX,
            priority=AudioPriority.CRITICAL_ORDER,
            source="ORDER_EVENT",
            is_speech=False,
        )
        self.director.request_audio_focus(req)
        self.assertIn("sfx_01", events)

        telemetry = self.director.get_telemetry()
        self.assertEqual(telemetry["active_buses"]["SFX"], "sfx_01")
        self.assertGreaterEqual(len(telemetry["recent_logs"]), 1)
        self.assertEqual(telemetry["recent_logs"][-1]["request_id"], "sfx_01")


class TestLiveDirectorAudioIntegration(unittest.TestCase):
    """Test LiveDirector coordinated execution with central AudioDirector."""

    def setUp(self):
        self.director = LiveDirector()

    def test_director_routes_audio_focus(self):
        action = ActionRequest.create(
            "TTS_INTERACTIVE",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"text": "Chào bạn!", "bus": "MC"},
        )
        decision = self.director.request_action(action)
        self.assertEqual(decision.verdict, ActionVerdict.EXECUTE_NOW)

        telemetry = self.director.audio_director.get_telemetry()
        self.assertEqual(telemetry["foreground_owner"], action.action_id)
        self.assertEqual(telemetry["active_buses"]["MC"], action.action_id)

    def test_director_releases_audio_on_complete(self):
        action = ActionRequest.create(
            "SFX_CHIME",
            ActionDomain.AUDIO,
            AudioPriority.SOCIAL_CHIME,
            {"bus": "SFX"},
        )
        self.director.request_action(action)
        self.assertEqual(self.director.audio_director.get_telemetry()["active_buses"]["SFX"], action.action_id)

        self.director.notify_action_complete(action.action_id, ActionDomain.AUDIO)
        self.assertNotIn("SFX", self.director.audio_director.get_telemetry()["active_buses"])

    def test_director_emergency_stop_mutes_audio(self):
        action = ActionRequest.create(
            "TIMELINE_SPEECH",
            ActionDomain.AUDIO,
            AudioPriority.TTS_TIMELINE,
            {"bus": "MC"},
        )
        self.director.request_action(action)

        cancelled = self.director.emergency_stop()
        self.assertIn(action.action_id, cancelled)
        self.assertIsNone(self.director.audio_director.get_telemetry()["foreground_owner"])


if __name__ == "__main__":
    unittest.main()
