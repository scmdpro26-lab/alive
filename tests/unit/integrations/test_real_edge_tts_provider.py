"""
Unit and Integration Tests for EdgeTTSProvider.
Tests Vietnamese Neural Speech synthesis, LRU caching, and circuit breaker fallbacks with mocked network calls.
"""

import asyncio
import os
import tempfile
import unittest
from unittest.mock import patch, AsyncMock, MagicMock

from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider


class TestRealEdgeTTSProvider(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.tts = EdgeTTSProvider()
        self.mock_audio_bytes = b"ID3\x03\x00\x00\x00\x00\x00#TSSE\x00\x00\x00\x0f\x00\x00\x00Lavf58.29.100" + b"\xff\xfb\x90\x00" * 150

    def test_provider_name_and_voices(self):
        self.assertEqual(self.tts.provider_name, "ResilientVietnameseTTS")
        voices = self.tts.get_available_voices()
        self.assertGreaterEqual(len(voices), 2)
        voice_ids = [v["voice_id"] for v in voices]
        self.assertIn("vi-VN-HoaiMyNeural", voice_ids)
        self.assertIn("vi-VN-NamMinhNeural", voice_ids)

    async def test_synthesize_empty_text_returns_empty_bytes(self):
        res1 = await self.tts.synthesize("")
        self.assertEqual(res1, b"")
        res2 = await self.tts.synthesize("   ")
        self.assertEqual(res2, b"")

    async def test_synthesize_real_audio_and_lru_cache(self):
        text = "Áo polo nam cao cấp co giãn 4 chiều đang giảm giá cực sốc!"
        
        async def mock_stream(self_comm):
            yield {"type": "audio", "data": self.mock_audio_bytes}

        with patch("edge_tts.Communicate.stream", side_effect=mock_stream, autospec=True) as mock_edge:
            # First call: Synthesize via mock network call
            audio1 = await self.tts.synthesize(text)
            self.assertEqual(audio1, self.mock_audio_bytes)
            self.assertEqual(mock_edge.call_count, 1)

            # Second call: Must hit in-memory LRU cache without hitting network again
            cache_key = f"{self.tts._default_voice}:{text}"
            self.assertIn(cache_key, self.tts._cache)
            audio2 = await self.tts.synthesize(text)
            self.assertEqual(audio1, audio2)
            self.assertEqual(mock_edge.call_count, 1, "Cache hit must not invoke network synthesis again")

    async def test_synthesize_and_save_to_file(self):
        text = "Xin chào các bạn đang xem livestream!"
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
            temp_path = tf.name

        async def mock_stream(self_comm):
            yield {"type": "audio", "data": self.mock_audio_bytes}

        try:
            with patch("edge_tts.Communicate.stream", side_effect=mock_stream, autospec=True):
                audio = await self.tts.synthesize(text, output_filepath=temp_path)
                self.assertTrue(os.path.exists(temp_path))
                self.assertGreater(os.path.getsize(temp_path), 200)
                self.assertEqual(len(audio), os.path.getsize(temp_path))
                self.assertEqual(audio, self.mock_audio_bytes)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    async def test_synthesize_google_fallback_when_edge_fails(self):
        """Test circuit breaker fallback to Google TTS when EdgeTTS fails."""
        text = "Thử nghiệm cơ chế dự phòng Google TTS khi Edge gián đoạn."
        google_audio_data = b"GOOGLE_TTS_STREAM_AUDIO_BYTES_TEST_" + b"1" * 600

        with patch("edge_tts.Communicate.stream", side_effect=Exception("EdgeTTS Connection Failed")):
            with patch.object(self.tts, "_synthesize_google", new_callable=AsyncMock, return_value=google_audio_data):
                audio = await self.tts.synthesize(text)
                self.assertEqual(audio, google_audio_data)

    async def test_synthesize_with_custom_voice_id(self):
        """Test synthesis with specific custom voice parameter."""
        text = "Giọng đọc nam trầm ấm đặc biệt."
        custom_voice = "vi-VN-NamMinhNeural"

        async def mock_stream(self_comm):
            yield {"type": "audio", "data": self.mock_audio_bytes}

        with patch("edge_tts.Communicate.stream", side_effect=mock_stream, autospec=True):
            audio = await self.tts.synthesize(text, voice_id=custom_voice)
            self.assertEqual(audio, self.mock_audio_bytes)
            expected_cache_key = f"{custom_voice}:{text}"
            self.assertIn(expected_cache_key, self.tts._cache)

    async def test_synthesize_sanitizes_quotes_and_markdown(self):
        """Test text cleaning (removing markdown asterisks and quotes) before caching/synthesis."""
        raw_text = 'Áo *Polo* "Hot" giảm giá'
        expected_clean = "Áo Polo Hot giảm giá"

        with patch.object(self.tts, "_synthesize_google", new_callable=AsyncMock) as mock_google:
            mock_google.return_value = self.mock_audio_bytes
            await self.tts.synthesize(raw_text)
            expected_cache_key = f"{self.tts._default_voice}:{expected_clean}"
            self.assertIn(expected_cache_key, self.tts._cache)


if __name__ == "__main__":
    unittest.main()
