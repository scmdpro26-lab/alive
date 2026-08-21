"""
Unit tests for TTS Voice Selector & Management REST API endpoints.
Verifies GET /api/tts/voices and POST /api/tts/voice.
"""

import json
import unittest

from autolive.app.main import handle_http_request
from autolive.app.lifecycle import system
from autolive.integrations.tts import ResilientTTSProvider


class TestTTSVoicesAPI(unittest.IsolatedAsyncioTestCase):

    async def test_get_tts_voices_endpoint(self):
        """Test GET /api/tts/voices returns active provider and voices list."""
        status_code, content_type, body = await handle_http_request(
            path="/api/tts/voices",
            method="GET",
            body=b"",
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(content_type, "application/json")
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertIn("selected_voice", data)
        self.assertIn("voices", data)
        self.assertGreater(len(data["voices"]), 0)

        # Check that VieNeu voices are included
        voice_ids = [v["id"] for v in data["voices"]]
        self.assertIn("female_southern_warm", voice_ids)
        self.assertIn("female_northern_clear", voice_ids)

    async def test_set_tts_voice_endpoint(self):
        """Test POST /api/tts/voice switches the active voice."""
        payload = json.dumps({"voice_id": "female_northern_clear"}).encode("utf-8")
        status_code, content_type, body = await handle_http_request(
            path="/api/tts/voice",
            method="POST",
            body=payload,
        )
        self.assertEqual(status_code, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["selected_voice"], "female_northern_clear")

        # Verify on system container
        self.assertEqual(system.tts_provider.selected_voice, "female_northern_clear")

    async def test_set_tts_voice_missing_payload(self):
        """Test POST /api/tts/voice with missing voice_id returns 400 error."""
        payload = json.dumps({}).encode("utf-8")
        status_code, content_type, body = await handle_http_request(
            path="/api/tts/voice",
            method="POST",
            body=payload,
        )
        self.assertEqual(status_code, 400)


if __name__ == "__main__":
    unittest.main()
