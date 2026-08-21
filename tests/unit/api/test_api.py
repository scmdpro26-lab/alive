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

    async def test_load_preset_endpoint(self):
        req_body = json.dumps({"industry": "fashion"}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/campaign/load_preset", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["industry"], "fashion")

    async def test_commerce_pin_pending_approval_in_assisted_mode(self):
        system.policy_guard.set_operating_mode("ASSISTED")
        req_body = json.dumps({"product_id": "SKU_POLO_01", "operator_approved": False}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/commerce/pin", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "pending_approval")
        self.assertEqual(data["decision"], "REQUIRE_OPERATOR_APPROVAL")

        # Now approve with operator_approved=True
        req_body_app = json.dumps({"product_id": "SKU_POLO_01", "operator_approved": True}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/commerce/pin", "POST", req_body_app)
        self.assertEqual(status, 200)
        data_app = json.loads(body.decode("utf-8"))
        self.assertEqual(data_app["status"], "success")

        # Restore
        system.policy_guard.set_operating_mode("AUTONOMOUS")

    async def test_mc_position_endpoint(self):
        req_body = json.dumps({"position": "PIP_TOP_RIGHT", "floating_mode": "FIXED"}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/mc/position", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["mc_position"], "PIP_TOP_RIGHT")
        self.assertEqual(data["mc_floating_mode"], "FIXED")

        # Verify state reflection
        status_s, _, body_s = await handle_http_request("/api/state", "GET", b"")
        self.assertEqual(status_s, 200)
        state_data = json.loads(body_s.decode("utf-8"))
        self.assertEqual(state_data["mc_position"], "PIP_TOP_RIGHT")
        self.assertEqual(state_data["mc_floating_mode"], "FIXED")

    async def test_director_scene_endpoint(self):
        req_body = json.dumps({
            "scene": "PRODUCT_SHOWCASE",
            "payload": {"product_id": "SKU_01", "badge": "HOT"}
        }).encode("utf-8")
        status, mime, body = await handle_http_request("/api/director/scene", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["current_scene"], "PRODUCT_SHOWCASE")
        self.assertEqual(data["scene_payload"]["badge"], "HOT")

        # Verify state DTO reflection
        status_s, _, body_s = await handle_http_request("/api/state", "GET", b"")
        self.assertEqual(status_s, 200)
        state_data = json.loads(body_s.decode("utf-8"))
        self.assertEqual(state_data["current_scene"], "PRODUCT_SHOWCASE")
        self.assertEqual(state_data["scene_payload"]["product_id"], "SKU_01")


if __name__ == "__main__":
    unittest.main()
