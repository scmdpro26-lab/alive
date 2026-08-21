"""
Unit tests for Path Traversal Protection, SEC-01 Loopback Token Enforcement & CSRF/Origin Barrier.
Tests strict file containment, loopback token enforcement, CSRF cross-origin blocking, and CORS origin whitelisting.
"""

import asyncio
import json
import unittest
from unittest.mock import MagicMock, AsyncMock

from autolive.app.main import handle_http_request, handle_client, SERVER_AUTH_TOKEN, is_trusted_origin


class TestSecurityBarrierAndTraversal(unittest.IsolatedAsyncioTestCase):

    async def test_path_traversal_blocked_etc_passwd(self):
        status, _, body = await handle_http_request("/../../../../../../etc/passwd", "GET", b"")
        self.assertEqual(status, 403)
        self.assertIn(b"Forbidden", body)

    async def test_path_traversal_blocked_obs_secret(self):
        status, _, body = await handle_http_request("/../../data/.obs_secret", "GET", b"")
        self.assertEqual(status, 403)
        self.assertIn(b"Forbidden", body)

    async def test_path_traversal_blocked_source_code(self):
        status, _, body = await handle_http_request("/../autolive/app/config.py", "GET", b"")
        self.assertEqual(status, 403)
        self.assertIn(b"Forbidden", body)

    async def test_path_traversal_url_encoded_attempts(self):
        status, _, body = await handle_http_request("/..%2f..%2fautolive/app/config.py", "GET", b"")
        self.assertEqual(status, 403)
        status2, _, body2 = await handle_http_request("/%2e%2e/%2e%2e/autolive/app/config.py", "GET", b"")
        self.assertEqual(status2, 403)

    async def test_valid_static_file_serving(self):
        status, mime, body = await handle_http_request("/index.html", "GET", b"")
        self.assertEqual(status, 200)
        self.assertIn("text/html", mime)
        self.assertIn(b"SCMD", body)

    async def _simulate_socket_request(self, method: str, path: str, client_ip: str = "192.168.1.50", headers: dict = None) -> str:
        headers = headers or {}
        req_lines = [f"{method} {path} HTTP/1.1", "Host: 127.0.0.1:8000"]
        for k, v in headers.items():
            req_lines.append(f"{k}: {v}")
        req_lines.append("\r\n")
        req_bytes = "\r\n".join(req_lines).encode("latin1")

        reader = asyncio.StreamReader()
        reader.feed_data(req_bytes)
        reader.feed_eof()

        written_data = bytearray()
        writer = MagicMock()
        writer.get_extra_info.return_value = (client_ip, 54321)
        writer.write = lambda b: written_data.extend(b)
        writer.drain = AsyncMock(return_value=None)
        writer.wait_closed = AsyncMock(return_value=None)

        await handle_client(reader, writer)
        return written_data.decode("latin1", errors="ignore")

    async def test_sec01_blocks_localhost_without_token(self):
        """SEC-01: Verifies loopback/localhost requests to /api/ are rejected without token."""
        resp = await self._simulate_socket_request("GET", "/api/state", client_ip="127.0.0.1")
        self.assertIn("403 Forbidden", resp)
        self.assertIn("SEC-01", resp)

    async def test_sec01_allows_localhost_with_token_header(self):
        """SEC-01: Verifies loopback/localhost requests to /api/ succeed when providing X-SCMD-Token."""
        resp = await self._simulate_socket_request(
            "GET",
            "/api/state",
            client_ip="127.0.0.1",
            headers={"X-SCMD-Token": SERVER_AUTH_TOKEN}
        )
        self.assertIn("200 OK", resp)

    async def test_sec01_allows_localhost_with_bearer_token(self):
        """SEC-01: Verifies loopback/localhost requests to /api/ succeed with Authorization: Bearer."""
        resp = await self._simulate_socket_request(
            "GET",
            "/api/state",
            client_ip="127.0.0.1",
            headers={"Authorization": f"Bearer {SERVER_AUTH_TOKEN}"}
        )
        self.assertIn("200 OK", resp)

    async def test_sec01_blocks_remote_get_api_without_token(self):
        """SEC-01: Remote LAN requests without token are blocked."""
        resp = await self._simulate_socket_request("GET", "/api/state", client_ip="192.168.1.50")
        self.assertIn("403 Forbidden", resp)

    async def test_sec01_allows_remote_with_token_header(self):
        """SEC-01: Remote LAN requests with valid token header are authorized."""
        resp = await self._simulate_socket_request(
            "GET",
            "/api/state",
            client_ip="192.168.1.50",
            headers={"X-SCMD-Token": SERVER_AUTH_TOKEN}
        )
        self.assertIn("200 OK", resp)

    async def test_sec01_csrf_barrier_blocks_cross_site_fetch(self):
        """SEC-01: Sec-Fetch-Site: cross-site from another browser tab is strictly blocked."""
        resp = await self._simulate_socket_request(
            "POST",
            "/api/show/emergency_stop",
            client_ip="127.0.0.1",
            headers={
                "Origin": "http://evil-attacker-website.com",
                "Sec-Fetch-Site": "cross-site",
                "X-SCMD-Token": SERVER_AUTH_TOKEN,
            }
        )
        self.assertIn("403 Forbidden", resp)
        self.assertIn("CSRF", resp)

    async def test_sec01_csrf_barrier_blocks_untrusted_origin(self):
        """SEC-01: Untrusted external Origin header is blocked even if token is spoofed."""
        resp = await self._simulate_socket_request(
            "POST",
            "/api/commerce/pin",
            client_ip="127.0.0.1",
            headers={
                "Origin": "http://malicious-site.xyz",
                "X-SCMD-Token": SERVER_AUTH_TOKEN,
            }
        )
        self.assertIn("403 Forbidden", resp)
        self.assertIn("CSRF", resp)

    async def test_sec01_cors_options_preflight_for_trusted_origin(self):
        """SEC-01: CORS OPTIONS preflight returns specific origin and NOT wildcard *."""
        resp = await self._simulate_socket_request(
            "OPTIONS",
            "/api/state",
            client_ip="127.0.0.1",
            headers={
                "Origin": "http://localhost:8000",
            }
        )
        self.assertIn("204 No Content", resp)
        self.assertIn("Access-Control-Allow-Origin: http://localhost:8000", resp)
        self.assertNotIn("Access-Control-Allow-Origin: *", resp)

    async def test_sec01_cors_options_preflight_for_untrusted_origin(self):
        """SEC-01: CORS OPTIONS preflight from untrusted origin is rejected."""
        resp = await self._simulate_socket_request(
            "OPTIONS",
            "/api/state",
            client_ip="127.0.0.1",
            headers={
                "Origin": "http://attacker-site.com",
            }
        )
        self.assertIn("403 Forbidden", resp)
        self.assertNotIn("Access-Control-Allow-Origin", resp)

    def test_is_trusted_origin_helper(self):
        """Unit tests for is_trusted_origin helper."""
        self.assertTrue(is_trusted_origin(""))
        self.assertTrue(is_trusted_origin(None))
        self.assertTrue(is_trusted_origin("null"))
        self.assertTrue(is_trusted_origin("http://localhost:8000"))
        self.assertTrue(is_trusted_origin("http://127.0.0.1:8000"))
        self.assertTrue(is_trusted_origin("http://192.168.1.100:8000", host="192.168.1.100:8000"))
        self.assertFalse(is_trusted_origin("http://evil.com"))
        self.assertFalse(is_trusted_origin("http://attacker.xyz:8000"))


if __name__ == "__main__":
    unittest.main()
