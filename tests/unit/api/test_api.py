"""
Unit tests for REST API endpoints and HTTP request handler.
"""

import json
import unittest

from autolive.app.main import handle_http_request
from autolive.app.lifecycle import system


class TestApiRoutes(unittest.IsolatedAsyncioTestCase):

    async def test_get_state_dto(self):
        status, mime, body = await handle_http_request("/api/state", "GET", b"")
        self.assertEqual(status, 200)
        self.assertEqual(mime, "application/json")
        data = json.loads(body.decode("utf-8"))
        self.assertIn("live_status", data)
        self.assertIn("product_name", data)
        self.assertIn("active_action_owners", data)

    async def test_get_inspector_dto(self):
        status, mime, body = await handle_http_request("/api/inspector", "GET", b"")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertIn("active_owners", data)
        self.assertIn("resume_queues", data)

    async def test_switch_product_endpoint(self):
        req_body = json.dumps({"product_id": "SKU_JEAN_02"}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/product/switch", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertIn("Quần Jean", data["product_name"])

    async def test_manual_override_endpoint(self):
        req_body = json.dumps({
            "action_type": "OPERATOR_FLASH_SALE",
            "domain": "AUDIO",
            "text": "Flash sale chỉ còn 5 phút cuối cùng!",
            "operator_id": "admin_quang"
        }).encode("utf-8")
        status, mime, body = await handle_http_request("/api/director/override", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertIn("action_id", data)

    async def test_inject_event_endpoint(self):
        req_body = json.dumps({
            "event_type": "COMMENT",
            "user_name": "Khách Hàng Test",
            "text": "Áo này size bao nhiêu?"
        }).encode("utf-8")
        status, mime, body = await handle_http_request("/api/events/inject", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "event_injected")

    async def test_emergency_stop_endpoint(self):
        status, mime, body = await handle_http_request("/api/show/emergency_stop", "POST", b"")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "emergency_stop_executed")


if __name__ == "__main__":
    unittest.main()
