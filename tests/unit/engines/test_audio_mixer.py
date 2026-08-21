"""
Unit tests for Studio Audio Mixer & Audio Cache Engine.
Verifies BGM smooth auto-ducking, restore, and LRU Audio Cache retrieval.
"""

import asyncio
import unittest

from autolive.engines.audio_mixer import AudioMixerEngine, AudioCache
from autolive.execution.audio_executor import AudioExecutor
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.action_types import ActionDomain, AudioPriority


class TestAudioMixerEngine(unittest.IsolatedAsyncioTestCase):

    def test_audio_cache_put_get_and_hit_rate(self):
        """Test LRU audio cache insertion, hit counting, and hit rate calculation."""
        cache = AudioCache(max_items=3)

        # 1. Put items
        cache.put("Xin chào", b"audio_01", voice_id="vi_female")
        cache.put("Cảm ơn bạn", b"audio_02", voice_id="vi_female")

        # 2. Cache Hit
        cached_1 = cache.get("Xin chào", voice_id="vi_female")
        self.assertEqual(cached_1, b"audio_01")
        self.assertEqual(cache.hits, 1)

        # 3. Cache Miss (different voice or text)
        cached_2 = cache.get("Xin chào", voice_id="vi_male")
        self.assertIsNone(cached_2)
        self.assertEqual(cache.misses, 1)

        self.assertAlmostEqual(cache.hit_rate, 0.5, places=2)

    def test_audio_cache_lru_eviction(self):
        """Test that oldest items are evicted when cache capacity is exceeded."""
        cache = AudioCache(max_items=2)
        cache.put("item1", b"data1")
        cache.put("item2", b"data2")
        cache.put("item3", b"data3")  # Evicts item1

        self.assertIsNone(cache.get("item1"))
        self.assertEqual(cache.get("item2"), b"data2")
        self.assertEqual(cache.get("item3"), b"data3")
        self.assertEqual(cache.size, 2)

    def test_audio_mixer_duck_and_unduck(self):
        """Test BGM ducking on speech and restoring on finish."""
        mixer = AudioMixerEngine(default_bgm_volume=0.70, default_duck_volume=0.15)

        self.assertEqual(mixer.current_volume, 0.70)
        self.assertFalse(mixer.is_ducked)

        # Speaker 1 begins talking
        mixer.duck()
        self.assertTrue(mixer.is_ducked)
        self.assertEqual(mixer.current_volume, 0.15)
        self.assertEqual(mixer.active_speech_count, 1)

        # Speaker 2 begins talking concurrently
        mixer.duck()
        self.assertEqual(mixer.active_speech_count, 2)
        self.assertEqual(mixer.current_volume, 0.15)

        # Speaker 1 finishes talking -> still ducked because Speaker 2 is talking
        mixer.unduck()
        self.assertTrue(mixer.is_ducked)
        self.assertEqual(mixer.current_volume, 0.15)
        self.assertEqual(mixer.active_speech_count, 1)

        # Speaker 2 finishes talking -> restored to 0.70
        mixer.unduck()
        self.assertFalse(mixer.is_ducked)
        self.assertEqual(mixer.current_volume, 0.70)
        self.assertEqual(mixer.active_speech_count, 0)

    async def test_audio_executor_integrates_mixer_and_cache(self):
        """Test that AudioExecutor automatically ducks BGM and leverages AudioCache."""
        mock_tts = MockTTSProvider()
        mixer = AudioMixerEngine()
        executor = AudioExecutor(tts_provider=mock_tts, audio_mixer=mixer)

        act = ActionRequest(
            action_id="act_audio_test_01",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Áo này còn hàng nha", "voice_id": "hoaimy", "duration_s": 0.05},
        )

        # First execution -> synthesis + cache store + duck
        success = await executor.execute(act)
        self.assertTrue(success)
        self.assertTrue(mixer.is_ducked)
        self.assertEqual(mixer.audio_cache.size, 1)

        # Wait for playback to complete -> unduck
        await asyncio.sleep(0.12)
        self.assertFalse(mixer.is_ducked)

        # Second execution of same phrase -> retrieved from cache (hits = 1)
        act2 = ActionRequest(
            action_id="act_audio_test_02",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Áo này còn hàng nha", "voice_id": "hoaimy", "duration_s": 0.05},
        )
        await executor.execute(act2)
        self.assertEqual(mixer.audio_cache.hits, 1)
        await asyncio.sleep(0.12)
        self.assertFalse(mixer.is_ducked)


if __name__ == "__main__":
    unittest.main()
