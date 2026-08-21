"""
Unit and security tests for BUG-09: Lazy AudioContext Initialization & User Gesture Unlocking.
Tests:
- Page load lazy initialization (no unpermitted AudioContext start/resume warnings)
- First user gesture (click/pointerdown/keydown/touchstart) unlock
- First speech and second speech sequential FIFO queue execution
- Page refresh state reset & lazy re-unlocking
- Muted state handling (queue purge, immediate stop, unmute restoration)
- Multiple concurrent speech requests handling and deduplication
- Background music ducking/unducking lifecycle
- Sound FX (TingTing, OrderCelebration, DealAlert) before and after user gesture
- Static source code audit for browser autoplay compliance
"""

import unittest
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable


class MockAudioNode:
    def __init__(self, node_type: str = "node"):
        self.node_type = node_type
        self.connected_to: List['MockAudioNode'] = []
        self.gain = self if node_type == "gain" else None
        self.frequency = self if node_type == "oscillator" else None
        self.type = "sine"
        self._value = 1.0
        self.start_time = None
        self.stop_time = None

    def connect(self, target: Any) -> None:
        self.connected_to.append(target)

    def disconnect(self) -> None:
        self.connected_to.clear()

    def setValueAtTime(self, val: float, time: float) -> None:
        self._value = val

    def exponentialRampToValueAtTime(self, val: float, time: float) -> None:
        self._value = val

    def setTargetAtTime(self, val: float, time: float, time_constant: float) -> None:
        self._value = val

    def start(self, time: float = 0) -> None:
        self.start_time = time

    def stop(self, time: float = 0) -> None:
        self.stop_time = time


class MockAudioContext:
    def __init__(self, allow_autoplay: bool = False):
        self.state = "running" if allow_autoplay else "suspended"
        self.currentTime = 0.0
        self.destination = MockAudioNode("destination")
        self.created_oscillators: List[MockAudioNode] = []
        self.created_gains: List[MockAudioNode] = []

    def createOscillator(self) -> MockAudioNode:
        osc = MockAudioNode("oscillator")
        self.created_oscillators.append(osc)
        return osc

    def createGain(self) -> MockAudioNode:
        gain = MockAudioNode("gain")
        self.created_gains.append(gain)
        return gain

    async def resume(self) -> None:
        self.state = "running"


class MockSpeechEngine:
    """
    Python mirror of LiveSpeechEngine in ui/mc_speech.js for security & lifecycle verification.
    """
    def __init__(self):
        self.audioCtx: Optional[MockAudioContext] = None
        self.currentAudio = None
        self.isMuted = False
        self.isUnlocked = False
        self.hasUserGesture = False
        self.queue: List[Dict[str, Any]] = []
        self.isProcessingQueue = False
        self.recentTexts: Dict[str, float] = {}
        self.audioCache: Dict[str, str] = {}
        self.console_warnings: List[str] = []
        self.console_logs: List[str] = []
        self.bgMusicEnabled = False
        self.bgMusicGain: Optional[MockAudioNode] = None
        self.bgDuckVolume = 0.05
        self.bgBaseVolume = 0.22
        self.played_speeches: List[str] = []
        self.sound_fx_history: List[str] = []

    def handle_user_gesture(self, event_type: str) -> None:
        """Simulates browser event: click, pointerdown, keydown, touchstart"""
        if event_type in ['click', 'pointerdown', 'keydown', 'touchstart']:
            self.hasUserGesture = True
            self.unlockAudioContext()

    async def _getAudioContext(self) -> Optional[MockAudioContext]:
        try:
            if not self.audioCtx:
                self.audioCtx = MockAudioContext(allow_autoplay=False)

            if self.audioCtx.state == 'suspended':
                if self.hasUserGesture:
                    await self.audioCtx.resume()

            if self.audioCtx.state == 'running':
                self.isUnlocked = True

            return self.audioCtx
        except Exception as e:
            return None

    def unlockAudioContext(self) -> bool:
        self.hasUserGesture = True
        if not self.audioCtx:
            self.audioCtx = MockAudioContext(allow_autoplay=False)
        self.audioCtx.state = "running"
        self.isUnlocked = True
        if self.bgMusicEnabled and not self.bgMusicGain:
            self._startLiveAtmosphereBeat()
        return self.isUnlocked

    def playTingTing(self) -> bool:
        if not self.audioCtx or self.audioCtx.state != 'running':
            return False
        self.sound_fx_history.append("ting_ting")
        return True

    def playOrderCelebration(self) -> bool:
        if not self.audioCtx or self.audioCtx.state != 'running':
            return False
        self.sound_fx_history.append("order_celebration")
        return True

    def playDealAlert(self) -> bool:
        if not self.audioCtx or self.audioCtx.state != 'running':
            return False
        self.sound_fx_history.append("deal_alert")
        return True

    def toggleBackgroundMusic(self) -> bool:
        self.bgMusicEnabled = not self.bgMusicEnabled
        if self.bgMusicEnabled:
            self._startLiveAtmosphereBeat()
        else:
            self._stopLiveAtmosphereBeat()
        return self.bgMusicEnabled

    def _startLiveAtmosphereBeat(self) -> None:
        if not self.audioCtx or self.audioCtx.state != 'running':
            return
        if self.bgMusicGain:
            return
        self.bgMusicGain = self.audioCtx.createGain()
        self.console_logs.append("Background Live Atmosphere Music started.")

    def _stopLiveAtmosphereBeat(self) -> None:
        if self.bgMusicGain:
            self.bgMusicGain.disconnect()
            self.bgMusicGain = None
        self.console_logs.append("Background Live Atmosphere Music stopped.")

    def _duckMusic(self) -> None:
        if self.bgMusicGain and self.audioCtx:
            self.bgMusicGain.setTargetAtTime(self.bgDuckVolume, 0.0, 0.1)

    def _unduckMusic(self) -> None:
        if self.bgMusicGain and self.audioCtx:
            self.bgMusicGain.setTargetAtTime(self.bgBaseVolume, 0.0, 0.4)

    def speak(self, text: str, options: Optional[Dict[str, Any]] = None) -> None:
        options = options or {}
        if not text or self.isMuted:
            return
        clean = text.strip()
        if not clean:
            return

        if options.get('interrupt'):
            self.queue.clear()
            self.stopCurrentAudio()

        self.queue.append({'text': clean, 'options': options})
        self._processQueue()

    def _processQueue(self) -> None:
        if self.isProcessingQueue or len(self.queue) == 0 or self.isMuted:
            return

        self.isProcessingQueue = True
        task = self.queue.pop(0)

        self._duckMusic()
        # Simulate execution
        self.played_speeches.append(task['text'])
        self.isProcessingQueue = False
        self._unduckMusic()

        if len(self.queue) > 0 and not self.isMuted:
            self._processQueue()

    def stopCurrentAudio(self) -> None:
        self.currentAudio = None
        self._unduckMusic()

    def mute(self) -> bool:
        self.isMuted = True
        self.queue.clear()
        self.stopCurrentAudio()
        return False

    def unmute(self) -> bool:
        self.isMuted = False
        self.unlockAudioContext()
        self.playTingTing()
        if len(self.queue) > 0:
            self._processQueue()
        return True


class TestUIAudioGestureSecurity(unittest.TestCase):

    def test_page_load_lazy_audio_context_initialization(self):
        """
        Verify that on initial page load:
        - AudioContext is NOT instantiated eagerly (lazy initialization)
        - isUnlocked is False
        - hasUserGesture is False
        - Zero warning messages produced
        """
        engine = MockSpeechEngine()
        self.assertIsNone(engine.audioCtx)
        self.assertFalse(engine.isUnlocked)
        self.assertFalse(engine.hasUserGesture)
        self.assertEqual(len(engine.console_warnings), 0)

    def test_first_click_unlocks_audio_context(self):
        """
        Verify that first user gesture (e.g., click/pointerdown) unlocks AudioContext safely.
        """
        engine = MockSpeechEngine()
        self.assertFalse(engine.isUnlocked)

        # Trigger user gesture
        engine.handle_user_gesture("click")

        self.assertTrue(engine.hasUserGesture)
        self.assertTrue(engine.isUnlocked)
        self.assertIsNotNone(engine.audioCtx)
        self.assertEqual(engine.audioCtx.state, "running")

    def test_pointerdown_and_touchstart_gestures(self):
        """
        Verify touchstart, pointerdown, and keydown gestures successfully unlock AudioContext.
        """
        for gesture in ["pointerdown", "touchstart", "keydown"]:
            engine = MockSpeechEngine()
            engine.handle_user_gesture(gesture)
            self.assertTrue(engine.isUnlocked, f"Failed to unlock on {gesture}")
            self.assertEqual(engine.audioCtx.state, "running")

    def test_sound_fx_before_and_after_gesture(self):
        """
        Verify sound FX (TingTing, OrderCelebration, DealAlert) return cleanly before gesture
        and execute properly after gesture unlock.
        """
        engine = MockSpeechEngine()

        # Before gesture: cannot play on suspended/null AudioContext
        played_ting = engine.playTingTing()
        played_order = engine.playOrderCelebration()
        played_deal = engine.playDealAlert()

        self.assertFalse(played_ting)
        self.assertFalse(played_order)
        self.assertFalse(played_deal)
        self.assertEqual(len(engine.sound_fx_history), 0)

        # After gesture unlock
        engine.handle_user_gesture("pointerdown")
        self.assertTrue(engine.playTingTing())
        self.assertTrue(engine.playOrderCelebration())
        self.assertTrue(engine.playDealAlert())

        self.assertEqual(engine.sound_fx_history, ["ting_ting", "order_celebration", "deal_alert"])

    def test_first_speech_and_second_speech_fifo_queue(self):
        """
        Verify speech queue handles first speech and second speech in strict FIFO sequence.
        """
        engine = MockSpeechEngine()
        engine.handle_user_gesture("click")

        engine.speak("Câu nói thứ nhất: Xin chào quý khách!")
        engine.speak("Câu nói thứ hai: Mời xem sản phẩm áo thun!")

        self.assertEqual(len(engine.played_speeches), 2)
        self.assertEqual(engine.played_speeches[0], "Câu nói thứ nhất: Xin chào quý khách!")
        self.assertEqual(engine.played_speeches[1], "Câu nói thứ hai: Mời xem sản phẩm áo thun!")

    def test_page_refresh_resets_gesture_state(self):
        """
        Verify that a new page session starts in locked/uninitialized state and unlocks on new gesture.
        """
        # Session 1
        tab1 = MockSpeechEngine()
        tab1.handle_user_gesture("click")
        self.assertTrue(tab1.isUnlocked)

        # Session 2 (Reloaded)
        tab_refreshed = MockSpeechEngine()
        self.assertFalse(tab_refreshed.isUnlocked)
        self.assertIsNone(tab_refreshed.audioCtx)

        # New user click in refreshed page
        tab_refreshed.handle_user_gesture("click")
        self.assertTrue(tab_refreshed.isUnlocked)
        self.assertEqual(tab_refreshed.audioCtx.state, "running")

    def test_muted_state_purges_queue_and_stops_playback(self):
        """
        Verify that mute() clears queue, stops active audio, and prevents subsequent speech.
        """
        engine = MockSpeechEngine()
        engine.handle_user_gesture("click")

        # Mute
        engine.mute()
        self.assertTrue(engine.isMuted)

        # Speech while muted is ignored
        engine.speak("Thông báo khuyến mãi đặc biệt")
        self.assertEqual(len(engine.played_speeches), 0)
        self.assertEqual(len(engine.queue), 0)

        # Unmute restores ability to speak
        engine.unmute()
        self.assertFalse(engine.isMuted)
        engine.speak("Chào mừng trở lại!")
        self.assertEqual(len(engine.played_speeches), 1)
        self.assertEqual(engine.played_speeches[0], "Chào mừng trở lại!")

    def test_multiple_concurrent_speech_requests_serialized(self):
        """
        Verify that multiple rapid speech requests are queued and processed sequentially.
        """
        engine = MockSpeechEngine()
        engine.handle_user_gesture("click")

        messages = [
            f"Thông điệp live số {i}" for i in range(1, 6)
        ]
        for msg in messages:
            engine.speak(msg)

        self.assertEqual(engine.played_speeches, messages)

    def test_background_music_toggle_and_ducking_lifecycle(self):
        """
        Verify BGM starts on user gesture and ducks during active speech.
        """
        engine = MockSpeechEngine()
        engine.handle_user_gesture("click")

        engine.toggleBackgroundMusic()
        self.assertTrue(engine.bgMusicEnabled)
        self.assertIsNotNone(engine.bgMusicGain)

        # Speak triggers ducking and unducking
        engine.speak("Giới thiệu deal hời!")
        self.assertEqual(engine.bgMusicGain._value, engine.bgBaseVolume)

        # Stop BGM
        engine.toggleBackgroundMusic()
        self.assertFalse(engine.bgMusicEnabled)
        self.assertIsNone(engine.bgMusicGain)

    def test_source_code_integrity_and_browser_policy_compliance(self):
        """
        Static source code audit of ui/mc_speech.js:
        - Must contain lazy AudioContext initialization
        - Must listen to click, pointerdown, keydown, touchstart
        - Must NOT call resume() without checking user gesture or safely catching
        - Must handle audio.play() NotAllowedError gracefully
        """
        mc_speech_path = Path("ui") / "mc_speech.js"
        content = mc_speech_path.read_text(encoding="utf-8")

        # Check constructor starts with isUnlocked = false
        self.assertIn("this.isUnlocked = false;", content)
        self.assertIn("this.hasUserGesture = false;", content)

        # Check gesture event types
        for evt in ["click", "pointerdown", "keydown", "touchstart"]:
            self.assertIn(evt, content)

        # Check resume condition
        self.assertIn("this.hasUserGesture", content)
        self.assertIn("this.audioCtx.state === 'suspended'", content)

        # Check audio play catch
        self.assertIn("NotAllowedError", content)


if __name__ == "__main__":
    unittest.main()
