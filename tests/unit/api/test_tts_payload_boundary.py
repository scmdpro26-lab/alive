import asyncio
import json
import time
import unittest
from unittest.mock import patch, AsyncMock
from autolive.app.main import handle_http_request
from autolive.integrations.tts.base_provider import MAX_TTS_TEXT_LENGTH
from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider

class TestTTSPayloadBoundary(unittest.IsolatedAsyncioTestCase):
    async def test_tts_length_matrix_and_provider_call_count(self):
        length_cases = [
            (0, False, 400),
            (1, True, 200),
            (1499, True, 200),
            (1500, True, 200),
            (1501, False, 400),
            (5000, False, 400),
            (50000, False, 400),
        ]

        for length, expect_valid, exp_code in length_cases:
            with self.subTest(length=length):
                test_text = 'A' * length if length > 0 else ''
                body = json.dumps({'text': test_text, 'voice': 'vi-VN-HoaiMyNeural'}).encode('utf-8')

                with patch('autolive.integrations.tts.edge_tts_provider.EdgeTTSProvider.synthesize', new_callable=AsyncMock) as mock_synth:
                    mock_synth.return_value = b'fake_mp3_audio_stream_data'

                    t0 = time.perf_counter()
                    status, content_type, response_body = await handle_http_request(
                        method='POST',
                        path='/api/tts/synthesize',
                        body=body,
                        headers={'content-type': 'application/json'}
                    )
                    latency_ms = (time.perf_counter() - t0) * 1000

                    self.assertEqual(status, exp_code)
                    if expect_valid:
                        self.assertEqual(mock_synth.call_count, 1)
                        self.assertEqual(content_type, 'audio/mpeg')
                    else:
                        # Provider MUST NOT be called for oversized or empty input
                        self.assertEqual(mock_synth.call_count, 0)
                        self.assertEqual(content_type, 'application/json')
                        err = json.loads(response_body.decode('utf-8'))
                        self.assertEqual(err['status'], 'error')
                        self.assertEqual(err['code'], 400)
                        self.assertLess(latency_ms, 50.0)

    async def test_unicode_vietnamese_and_emoji_handling(self):
        valid_complex_texts = [
            'Chào mừng quý khách đến với livestream SCMD Auto Live! 🎉🔥',
            'Áo polo thể thao cao cấp, chất liệu thoáng khí, co giãn 4 chiều cực đẹp ạ!',
            'Tiếng Việt có dấu: ă â đ ê ô ơ ư ắ ằ ẳ ẵ ặ ấ ầ ổ ỗ ộ ứ ừ ử ữ ự',
        ]

        for text in valid_complex_texts:
            with self.subTest(text=text[:30]):
                body = json.dumps({'text': text}).encode('utf-8')
                with patch('autolive.integrations.tts.edge_tts_provider.EdgeTTSProvider.synthesize', new_callable=AsyncMock) as mock_synth:
                    mock_synth.return_value = b'fake_audio'
                    status, content_type, _ = await handle_http_request(
                        method='POST',
                        path='/api/tts/synthesize',
                        body=body,
                        headers={'content-type': 'application/json'}
                    )
                    self.assertEqual(status, 200)
                    self.assertEqual(mock_synth.call_count, 1)

    async def test_malformed_non_string_and_invalid_payloads(self):
        invalid_bodies = [
            json.dumps({'text': None}).encode('utf-8'),
            json.dumps({'text': 123456}).encode('utf-8'),
            json.dumps({'text': ['array_text']}).encode('utf-8'),
            json.dumps({'text': {'nested': 'obj'}}).encode('utf-8'),
            b'not_a_json_payload_syntax_error',
            json.dumps([1, 2, 3]).encode('utf-8'),
        ]

        for b in invalid_bodies:
            with self.subTest(payload=b[:30]):
                with patch('autolive.integrations.tts.edge_tts_provider.EdgeTTSProvider.synthesize', new_callable=AsyncMock) as mock_synth:
                    status, content_type, response_body = await handle_http_request(
                        method='POST',
                        path='/api/tts/synthesize',
                        body=b,
                        headers={'content-type': 'application/json'}
                    )
                    self.assertEqual(status, 400)
                    self.assertEqual(content_type, 'application/json')
                    self.assertEqual(mock_synth.call_count, 0)
                    err = json.loads(response_body.decode('utf-8'))
                    self.assertEqual(err['status'], 'error')

    def test_direct_provider_oversized_text_raises_value_error(self):
        provider = EdgeTTSProvider()
        with self.assertRaises(ValueError) as ctx:
            asyncio.run(provider.synthesize('X' * 1501))
        self.assertIn('vượt quá giới hạn tối đa', str(ctx.exception))