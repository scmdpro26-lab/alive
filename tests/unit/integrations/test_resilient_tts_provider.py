"""
Unit tests for Resilient Hybrid TTS Provider (VieNeu Local + Cloud Failover + Circuit Breaker).
Verifies VNTextNormalizer, 0ms audio caching, automatic failover on timeout/errors,
and circuit breaker tripping & recovery.
"""

import asyncio
import time
import unittest

from autolive.integrations.tts.base_provider import TTSProviderInterface
from autolive.integrations.tts.vieneu_provider import VieNeuLocalProvider, VNTextNormalizer
from autolive.integrations.tts.resilient_provider import ResilientTTSProvider


class MockFailingLocalProvider(TTSProviderInterface):
    """Mock local provider that can simulate delay, errors, or success."""

    def __init__(self, mode="success", delay_s=0.0):
        self.mode = mode
        self.delay_s = delay_s
        self.call_count = 0
        self.is_available = True

    @property
    def provider_name(self) -> str:
        return "MockLocalProvider"

    async def synthesize(self, text: str, voice_id=None, rate="+0%", pitch="+0Hz", output_filepath=None) -> bytes:
        self.call_count += 1
        if self.delay_s > 0:
            await asyncio.sleep(self.delay_s)
        if self.mode == "error":
            raise RuntimeError("Simulated ONNX CPU OOM or engine crash")
        return b"RIFF_LOCAL_MOCK_WAV_AUDIO"

    def get_available_voices(self):
        return [{"id": "female_southern_warm", "name": "Mock Voice"}]


class MockCloudFallbackProvider(TTSProviderInterface):
    """Mock cloud fallback provider (EdgeTTS)."""

    def __init__(self):
        self.call_count = 0

    @property
    def provider_name(self) -> str:
        return "MockCloudProvider"

    async def synthesize(self, text: str, voice_id=None, rate="+0%", pitch="+0Hz", output_filepath=None) -> bytes:
        self.call_count += 1
        return b"RIFF_CLOUD_MOCK_WAV_AUDIO"

    def get_available_voices(self):
        return [{"id": "vi-VN-HoaiMyNeural", "name": "Cloud Voice"}]


class TestVNTextNormalizer(unittest.TestCase):
    """Test Vietnamese Text Normalization for E-commerce & Livestream Speech."""

    def test_normalize_currencies(self):
        text_1 = "Áo polo giá chỉ 199k hôm nay"
        norm_1 = VNTextNormalizer.normalize(text_1)
        self.assertIn("199 nghìn đồng", norm_1)

        text_2 = "Sale sốc 199.000đ nhanh tay"
        norm_2 = VNTextNormalizer.normalize(text_2)
        self.assertIn("199 nghìn đồng", norm_2)

        text_3 = "Combo 1.500.000 VND cực xịn"
        norm_3 = VNTextNormalizer.normalize(text_3)
        self.assertIn("1 triệu 500 nghìn đồng", norm_3)

    def test_normalize_percentages(self):
        text = "Giảm ngay 35% duy nhất trong phiên live"
        norm = VNTextNormalizer.normalize(text)
        self.assertIn("35 phần trăm", norm)

    def test_normalize_clothing_sizes_and_specs(self):
        text = "Mẫu nam cao 1m75 nặng 68kg mặc size L cực chuẩn form"
        norm = VNTextNormalizer.normalize(text)
        self.assertIn("1 mét 75", norm)
        self.assertIn("68 ki lô gam", norm)
        self.assertIn("size lờ", norm)

        text_sizes = "Đủ size S size M size XL và size 2XL"
        norm_sizes = VNTextNormalizer.normalize(text_sizes)
        self.assertIn("size ét", norm_sizes)
        self.assertIn("size em", norm_sizes)
        self.assertIn("size ích lờ", norm_sizes)
        self.assertIn("size hai ích lờ", norm_sizes)

    def test_strip_emojis_and_symbols(self):
        text = "🔥 MUA NGAY ⚡ DEAL SỐC 🛒 BẤM GIỎ HÀNG 🎉"
        norm = VNTextNormalizer.normalize(text)
        self.assertEqual(norm, "MUA NGAY DEAL SỐC BẤM GIỎ HÀNG")
        self.assertNotIn("🔥", norm)
        self.assertNotIn("🛒", norm)


class TestResilientTTSProvider(unittest.IsolatedAsyncioTestCase):
    """Test Resilient Hybrid TTS Orchestration, Caching, and Circuit Breaker."""

    async def test_cache_hit_zero_latency(self):
        """Hit cache returns audio in 0ms without invoking providers."""
        local = MockFailingLocalProvider(mode="success")
        cloud = MockCloudFallbackProvider()
        resilient = ResilientTTSProvider(local_provider=local, cloud_fallback=cloud)

        text = "Chào mừng quý khách đến với livestream"
        # First call -> synthesis & store
        audio_1 = await resilient.synthesize(text)
        self.assertEqual(audio_1, b"RIFF_LOCAL_MOCK_WAV_AUDIO")
        self.assertEqual(local.call_count, 1)
        self.assertEqual(cloud.call_count, 0)

        # Second call -> 0ms cache hit
        audio_2 = await resilient.synthesize(text)
        self.assertEqual(audio_2, b"RIFF_LOCAL_MOCK_WAV_AUDIO")
        self.assertEqual(local.call_count, 1)  # Did not increment
        self.assertEqual(cloud.call_count, 0)

        telemetry = resilient.get_telemetry()
        self.assertEqual(telemetry["cache_hits"], 1)
        self.assertEqual(telemetry["cache_size"], 1)

    async def test_automatic_failover_on_local_error(self):
        """When local engine errors, failover seamlessly to Cloud Fallback."""
        local = MockFailingLocalProvider(mode="error")
        cloud = MockCloudFallbackProvider()
        resilient = ResilientTTSProvider(local_provider=local, cloud_fallback=cloud)

        audio = await resilient.synthesize("Sản phẩm này còn đủ size nha")
        self.assertEqual(audio, b"RIFF_CLOUD_MOCK_WAV_AUDIO")
        self.assertEqual(local.call_count, 1)
        self.assertEqual(cloud.call_count, 1)

        telemetry = resilient.get_telemetry()
        self.assertEqual(telemetry["cloud_failovers"], 1)
        self.assertEqual(telemetry["consecutive_local_failures"], 1)

    async def test_automatic_failover_on_local_timeout(self):
        """When local engine takes too long (> local_timeout_s), failover to Cloud."""
        local = MockFailingLocalProvider(mode="success", delay_s=0.08)
        cloud = MockCloudFallbackProvider()
        resilient = ResilientTTSProvider(
            local_provider=local,
            cloud_fallback=cloud,
            local_timeout_s=0.02,  # Strict short timeout
        )

        audio = await resilient.synthesize("Nhanh tay bấm vào giỏ hàng")
        self.assertEqual(audio, b"RIFF_CLOUD_MOCK_WAV_AUDIO")
        self.assertEqual(cloud.call_count, 1)

    async def test_circuit_breaker_tripping_and_recovery(self):
        """3 consecutive failures trips circuit breaker, bypassing local engine until cooldown."""
        local = MockFailingLocalProvider(mode="error")
        cloud = MockCloudFallbackProvider()
        resilient = ResilientTTSProvider(
            local_provider=local,
            cloud_fallback=cloud,
            circuit_breaker_threshold=3,
            circuit_breaker_reset_timeout_s=0.1,  # Short cooldown for test
        )

        # Trigger 3 failures
        await resilient.synthesize("Câu 1")
        await resilient.synthesize("Câu 2")
        await resilient.synthesize("Câu 3")

        self.assertEqual(local.call_count, 3)
        self.assertEqual(cloud.call_count, 3)
        self.assertTrue(resilient.is_circuit_open)

        # 4th call while circuit is open -> bypasses local engine completely
        await resilient.synthesize("Câu 4")
        self.assertEqual(local.call_count, 3)  # Did not attempt local
        self.assertEqual(cloud.call_count, 4)

        # Wait for cooldown to expire
        await asyncio.sleep(0.12)
        self.assertFalse(resilient.is_circuit_open)

        # Recover local engine
        local.mode = "success"
        audio = await resilient.synthesize("Câu 5 hồi phục")
        self.assertEqual(audio, b"RIFF_LOCAL_MOCK_WAV_AUDIO")
        self.assertEqual(local.call_count, 4)


if __name__ == "__main__":
    unittest.main()
