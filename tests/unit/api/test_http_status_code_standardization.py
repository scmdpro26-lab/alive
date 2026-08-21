"""
Unit and integration tests for BUG-11: Standardization of HTTP Response Status Codes & Error Integrity.
Verifies that failure scenarios return semantic HTTP error status codes (400, 403, 404, 409, 500)
instead of false 200 OK responses.
"""

import json
import pytest
from autolive.app.main import handle_http_request, json_response
from autolive.app.lifecycle import system


@pytest.mark.anyio
class TestHTTPStatusCodeStandardization:

    async def test_get_state_normal_returns_200(self):
        """GET /api/state returns HTTP 200 OK with valid ShowState DTO."""
        status_code, content_type, body = await handle_http_request("/api/state", "GET", b"")
        assert status_code == 200
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert "show_id" in data
        assert "live_status" in data

    async def test_director_override_invalid_domain_returns_400(self):
        """POST /api/director/override with invalid domain returns HTTP 400 Bad Request."""
        payload = {"domain": "INVALID_SPACE_DOMAIN", "action_type": "FORCE_CTA", "text": "Hello"}
        status_code, content_type, body = await handle_http_request(
            "/api/director/override",
            "POST",
            json.dumps(payload).encode("utf-8"),
        )
        assert status_code == 400
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 400
        assert "không hợp lệ" in data["message"]

    async def test_timeline_update_empty_payload_returns_400(self):
        """POST /api/timeline/update with empty payload/segments returns HTTP 400 Bad Request."""
        status_code, content_type, body = await handle_http_request(
            "/api/timeline/update",
            "POST",
            json.dumps({}).encode("utf-8"),
        )
        assert status_code == 400
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 400

    async def test_commerce_pin_empty_sku_returns_400(self):
        """POST /api/commerce/pin with empty/missing product_id returns HTTP 400 Bad Request."""
        status_code, content_type, body = await handle_http_request(
            "/api/commerce/pin",
            "POST",
            json.dumps({"product_id": ""}).encode("utf-8"),
        )
        assert status_code == 400
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 400

    async def test_commerce_pin_nonexistent_product_returns_404(self):
        """POST /api/commerce/pin with nonexistent product returns HTTP 404 Not Found."""
        status_code, content_type, body = await handle_http_request(
            "/api/commerce/pin",
            "POST",
            json.dumps({"product_id": "SKU_NONEXISTENT_9999"}).encode("utf-8"),
        )
        assert status_code == 404
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 404

    async def test_commerce_simulate_order_exceeding_inventory_returns_409(self):
        """POST /api/commerce/simulate_order with quantity exceeding available stock returns HTTP 409 Conflict."""
        # Enable allow_simulations to bypass live guardrail and reach inventory validation
        orig_allow = system.config.allow_simulations
        system.config.allow_simulations = True
        try:
            prod = system.queue_engine.queue.get_active_product() or system.queue_engine.queue.products[0]
            payload = {
                "product_id": prod.product_id,
                "sku_id": prod.variants[0].sku_id if prod.variants else "SKU_P_M",
                "buyer_name": "Test User",
                "quantity": 999999,  # Far exceeds available stock
            }
            status_code, content_type, body = await handle_http_request(
                "/api/commerce/simulate_order",
                "POST",
                json.dumps(payload).encode("utf-8"),
            )
            assert status_code == 409
            assert content_type == "application/json"
            data = json.loads(body.decode("utf-8"))
            assert data["status"] == "error"
            assert data["code"] == 409
            assert "Tồn kho không đủ" in data["message"]
        finally:
            system.config.allow_simulations = orig_allow

    async def test_switch_product_nonexistent_returns_404(self):
        """POST /api/product/switch with nonexistent SKU returns HTTP 404 Not Found."""
        status_code, content_type, body = await handle_http_request(
            "/api/product/switch",
            "POST",
            json.dumps({"product_id": "SKU_UNKNOWN_XYZ"}).encode("utf-8"),
        )
        assert status_code == 404
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 404

    async def test_malformed_json_body_returns_400(self):
        """Sending malformed non-JSON body to POST endpoint returns HTTP 400 Bad Request."""
        status_code, content_type, body = await handle_http_request(
            "/api/commerce/pin",
            "POST",
            b"{invalid_json: true,",
        )
        assert status_code == 400
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 400
        assert "JSON không hợp lệ" in data["message"]

    async def test_json_response_helper_semantics(self):
        """Unit test for json_response helper status extraction logic."""
        # 1. Standard success dictionary
        s1, _, b1 = json_response({"status": "success", "data": 123})
        assert s1 == 200

        # 2. Error dict without explicit code
        s2, _, b2 = json_response({"status": "error", "message": "Failed"})
        assert s2 == 400
        assert json.loads(b2)["code"] == 400

        # 3. Error dict with explicit 404 code
        s3, _, _ = json_response({"status": "error", "code": 404, "message": "Not Found"})
        assert s3 == 404

        # 4. Conflict dict with 409 code
        s4, _, _ = json_response({"status": "error", "code": 409, "message": "Out of stock"})
        assert s4 == 409

        # 5. Pending approval with 202 code
        s5, _, _ = json_response({"status": "pending_approval", "code": 202})
        assert s5 == 202
