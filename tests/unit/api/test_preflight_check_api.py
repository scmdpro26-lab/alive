"""
Unit tests for Pre-Flight Readiness Checklist Endpoint (GET /api/preflight/check)
"""

import pytest
import json
from unittest.mock import patch, AsyncMock, MagicMock

from autolive.api.routes import handle_preflight_check
from autolive.app.main import handle_http_request
from autolive.app.lifecycle import system


class TestPreflightCheckAPI:

    @pytest.mark.asyncio
    async def test_handle_preflight_check_structure(self):
        with patch("autolive.integrations.audio.auto_setup_audio.verify_and_setup_audio_flow", new_callable=AsyncMock) as mock_audio:
            mock_audio.return_value = {
                "status": "ready",
                "message": "VB-Cable đã được cài đặt thành công."
            }
            resp = await handle_preflight_check()
            assert resp["code"] == 200
            assert "checks" in resp
            assert "virtual_audio" in resp
            
            # Check all 6 components
            checks = resp["checks"]
            assert "obs_websocket" in checks
            assert "pinned_product" in checks
            assert "timeline_segments" in checks
            assert "server_state" in checks
            assert "product_queue" in checks
            assert "virtual_audio" in checks

            # Check virtual_audio contract
            va = resp["virtual_audio"]
            assert va["verified"] is True
            assert va["status"] == "ready"
            assert "thành công" in va["message"]

    @pytest.mark.asyncio
    async def test_handle_preflight_check_virtual_audio_error(self):
        with patch("autolive.integrations.audio.auto_setup_audio.verify_and_setup_audio_flow", new_callable=AsyncMock) as mock_audio:
            mock_audio.return_value = {
                "status": "error",
                "message": "Chưa cài đặt VB-Cable và cài đặt tự động thất bại."
            }
            resp = await handle_preflight_check()
            assert resp["code"] == 200
            assert resp["ready"] is False
            assert resp["virtual_audio"]["verified"] is False
            assert resp["virtual_audio"]["status"] == "error"

    @pytest.mark.asyncio
    async def test_http_preflight_check_endpoint(self):
        with patch("autolive.integrations.audio.auto_setup_audio.verify_and_setup_audio_flow", new_callable=AsyncMock) as mock_audio:
            mock_audio.return_value = {
                "status": "ready",
                "message": "VB-Cable đã được cài đặt thành công."
            }
            status_code, content_type, body = await handle_http_request(
                path="/api/preflight/check",
                method="GET",
                body=b"",
                headers={}
            )
            assert status_code == 200
            assert content_type == "application/json"
            data = json.loads(body.decode("utf-8"))
            assert "virtual_audio" in data
            assert data["virtual_audio"]["status"] == "ready"
