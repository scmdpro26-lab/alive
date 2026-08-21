"""
Unit and Integration Tests for RealVNyanAdapter.
Tests real-time animation triggering, facial expressions, hotkeys, state tracking, and WebSocket communication.
"""

import asyncio
import json
import unittest
import websockets

from autolive.integrations.vnyan.real_adapter import RealVNyanAdapter


class TestRealVNyanAdapter(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = RealVNyanAdapter(host="localhost", port=18888)

    async def asyncTearDown(self):
        await self.adapter.disconnect()

    async def test_standalone_fallback_mode_when_vnyan_offline(self):
        """Test adapter safely falls back to standalone/overlay tracking when VNyan server is not running."""
        ok = await self.adapter.connect(host="localhost", port=19999)
        self.assertTrue(ok)
        # Even if offline, adapter handles commands safely and tracks local state
        self.assertFalse(self.adapter.is_connected)

        info = self.adapter.status_info
        self.assertFalse(info["connected"])
        self.assertEqual(info["current_action"], "IDLE")

    async def test_animation_and_expression_tracking(self):
        """Test trigger_action, set_expression, set_hotkey state tracking."""
        await self.adapter.connect(host="localhost", port=19999)

        # Trigger actions
        ok1 = await self.adapter.trigger_action("POINT_CART", {"slot": 1})
        self.assertTrue(ok1)
        self.assertEqual(self.adapter.current_action, "POINT_CART")
        self.assertIn("POINT_CART", self.adapter.action_history)

        ok2 = await self.adapter.trigger_action("CELEBRATE")
        self.assertTrue(ok2)
        self.assertEqual(self.adapter.current_action, "CELEBRATE")

        # Set expression
        ok3 = await self.adapter.set_expression("HAPPY", duration_s=2.0)
        self.assertTrue(ok3)
        self.assertEqual(self.adapter.current_expression, "HAPPY")

        # Set hotkey
        ok4 = await self.adapter.set_hotkey("F1_CHEER")
        self.assertTrue(ok4)

        # Verify messages sent counter
        self.assertGreaterEqual(self.adapter.messages_sent, 4)

    async def test_live_websocket_server_communication(self):
        """Test real WebSocket transmission against a live mock WebSocket server."""
        received_messages = []

        async def mock_vnyan_server(websocket):
            async for msg in websocket:
                received_messages.append(json.loads(msg))

        # Start temporary WebSocket server on port 18889
        server = await websockets.serve(mock_vnyan_server, "127.0.0.1", 18889)

        try:
            live_adapter = RealVNyanAdapter(host="127.0.0.1", port=18889)
            connected = await live_adapter.connect()
            self.assertTrue(connected)
            self.assertTrue(live_adapter.is_connected)

            # Send trigger
            await live_adapter.trigger_action("GREETING", {"greeting_type": "BOW"})
            # Send expression
            await live_adapter.set_expression("SMILE")
            # Send hotkey
            await live_adapter.set_hotkey("EFFECT_CONFETTI")

            # Allow loop to deliver socket packets
            await asyncio.sleep(0.05)

            self.assertEqual(len(received_messages), 3)
            self.assertEqual(received_messages[0]["action"], "trigger")
            self.assertEqual(received_messages[0]["name"], "GREETING")
            self.assertEqual(received_messages[1]["action"], "expression")
            self.assertEqual(received_messages[1]["name"], "SMILE")
            self.assertEqual(received_messages[2]["action"], "hotkey")
            self.assertEqual(received_messages[2]["name"], "EFFECT_CONFETTI")

            await live_adapter.disconnect()
            self.assertFalse(live_adapter.is_connected)

        finally:
            server.close()
            await server.wait_closed()


if __name__ == "__main__":
    unittest.main()
