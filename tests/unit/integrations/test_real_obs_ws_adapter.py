"""
Unit and Integration Tests for OBSWebSocketAdapter.
Tests connection lifecycle, scene switching, source visibility, input settings, and stream telemetry.
"""

import asyncio
import unittest
from unittest.mock import MagicMock, patch

from autolive.integrations.obs.obs_ws_adapter import OBSWebSocketAdapter


class TestRealOBSWebSocketAdapter(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = OBSWebSocketAdapter(host="localhost", port=4455, password="secret_obs_pwd")

    async def asyncTearDown(self):
        await self.adapter.disconnect()

    async def test_connect_offline_graceful_handling(self):
        """Test adapter handles offline OBS instance gracefully without raising unhandled exceptions."""
        ok = await self.adapter.connect(host="127.0.0.1", port=4499)
        self.assertFalse(ok)
        self.assertFalse(self.adapter.is_connected)

    async def test_obs_client_mock_interactions(self):
        """Test OBS WebSocket calls with mocked obsws_python client."""
        mock_req_client = MagicMock()
        mock_scene_res = MagicMock()
        mock_scene_res.current_program_scene_name = "LIVE_MAIN_SCENE"
        mock_req_client.get_current_program_scene.return_value = mock_scene_res

        with patch("obsws_python.ReqClient", return_value=mock_req_client):
            ok = await self.adapter.connect()
            self.assertTrue(ok)
            self.assertTrue(self.adapter.is_connected)
            self.assertEqual(self.adapter.current_scene, "LIVE_MAIN_SCENE")

            # 1. Switch Scene
            switch_ok = await self.adapter.set_current_program_scene("DEMO_PRODUCT_SCENE")
            self.assertTrue(switch_ok)
            self.assertEqual(self.adapter.current_scene, "DEMO_PRODUCT_SCENE")
            mock_req_client.set_current_program_scene.assert_called_with("DEMO_PRODUCT_SCENE")

            # 2. Get Current Scene
            cur_scene = await self.adapter.get_current_program_scene()
            self.assertEqual(cur_scene, "LIVE_MAIN_SCENE")

            # 3. Set Source Visibility
            mock_item_id_res = MagicMock()
            mock_item_id_res.scene_item_id = 42
            mock_req_client.get_scene_item_id.return_value = mock_item_id_res

            vis_ok = await self.adapter.set_source_visibility("LIVE_MAIN_SCENE", "Banner_Sale", True)
            self.assertTrue(vis_ok)
            mock_req_client.set_scene_item_enabled.assert_called_with("LIVE_MAIN_SCENE", 42, True)

            # 4. Set Input Settings
            set_ok = await self.adapter.set_input_settings("Product_Price_Text", {"text": "199.000đ"})
            self.assertTrue(set_ok)
            mock_req_client.set_input_settings.assert_called_with("Product_Price_Text", {"text": "199.000đ"}, overlay=True)

            # 5. Get Stream Status
            mock_stream_res = MagicMock()
            mock_stream_res.output_active = True
            mock_stream_res.output_duration = 3600
            mock_req_client.get_stream_status.return_value = mock_stream_res

            status = await self.adapter.get_stream_status()
            self.assertTrue(status["connected"])
            self.assertTrue(status["output_active"])
            self.assertEqual(status["output_duration"], 3600)

            # 6. Disconnect
            await self.adapter.disconnect()
            self.assertFalse(self.adapter.is_connected)


if __name__ == "__main__":
    unittest.main()
