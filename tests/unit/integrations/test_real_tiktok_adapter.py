"""
Unit and Integration Tests for RealTikTokLiveAdapter.
Tests live connection lifecycle, event ingestion, telemetry, and HMAC-SHA256 signature verification.
"""

import asyncio
import hashlib
import hmac
import json
import time
import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.integrations.tiktok.real_adapter import (
    RealTikTokLiveAdapter,
    verify_tiktok_webhook_signature,
)


class TestRealTikTokLiveAdapter(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = RealTikTokLiveAdapter()
        self.received_events: list[NormalizedEvent] = []

        async def _callback(event: NormalizedEvent):
            self.received_events.append(event)

        self.adapter.set_event_callback(_callback)

    async def asyncTearDown(self):
        await self.adapter.disconnect()

    async def test_connect_and_disconnect_lifecycle(self):
        """Test connection lifecycle with @username and plain username."""
        # Connect with @username
        ok = await self.adapter.connect("@my_shop_vietnam")
        self.assertTrue(ok)
        self.assertEqual(self.adapter.username, "@my_shop_vietnam")
        self.assertEqual(self.adapter.room_id, "my_shop_vietnam")
        self.assertTrue(self.adapter.is_connected)

        info = self.adapter.connection_info
        self.assertTrue(info["connected"])
        self.assertEqual(info["username"], "@my_shop_vietnam")

        # Disconnect
        await self.adapter.disconnect()
        self.assertFalse(self.adapter.is_connected)

        # Empty username check
        ok_empty = await self.adapter.connect("   ")
        self.assertFalse(ok_empty)

    async def test_ingest_all_event_types(self):
        """Test normalizer and callback emission for comment, gift, order, like, follow, share."""
        await self.adapter.connect("@shop_test")

        # 1. Comment
        c_evt = await self.adapter.ingest_comment("Minh Quân", "Có size XL không shop?")
        self.assertIsNotNone(c_evt)
        self.assertEqual(c_evt.event_type, EventType.COMMENT)
        self.assertEqual(c_evt.payload["user_name"], "Minh Quân")
        self.assertEqual(c_evt.payload["text"], "Có size XL không shop?")

        # 2. Gift
        g_evt = await self.adapter.ingest_gift("Hồng Nhung", "Hoa Hồng", diamond_count=5, repeat_count=2)
        self.assertIsNotNone(g_evt)
        self.assertEqual(g_evt.event_type, EventType.GIFT)
        self.assertEqual(g_evt.payload["gift_name"], "Hoa Hồng")
        self.assertEqual(g_evt.payload["diamond_count"], 5)
        self.assertEqual(g_evt.payload["repeat_count"], 2)

        # 3. Order
        o_evt = await self.adapter.ingest_order("ord_real_001", "Hoàng Nam", "Áo Polo Cao Cấp", quantity=2, total_amount=398000.0)
        self.assertIsNotNone(o_evt)
        self.assertEqual(o_evt.event_type, EventType.ORDER)
        self.assertEqual(o_evt.payload["order_id"], "ord_real_001")
        self.assertEqual(o_evt.payload["total_amount"], 398000.0)

        # 4. Like
        l_evt = await self.adapter.ingest_likes("Khách Xem", count=15, total=500)
        self.assertIsNotNone(l_evt)
        self.assertEqual(l_evt.event_type, EventType.LIKE)
        self.assertEqual(self.adapter.total_likes, 500)

        # 5. Follow
        f_evt = await self.adapter.ingest_follow("Thùy Dung")
        self.assertIsNotNone(f_evt)
        self.assertEqual(f_evt.event_type, EventType.FOLLOW)

        # 6. Share
        s_evt = await self.adapter.ingest_share("Bảo Long")
        self.assertIsNotNone(s_evt)
        self.assertEqual(s_evt.event_type, EventType.SHARE)

        # Verify all 6 events reached the callback
        self.assertEqual(len(self.received_events), 6)
        self.assertEqual(self.adapter.events_received, 6)

    async def test_convenience_injection_interface(self):
        """Test send_* compatibility methods."""
        await self.adapter.connect("@shop_compat")

        c = await self.adapter.send_comment("UserA", "Hello")
        self.assertEqual(c.payload["user_name"], "UserA")

        g = await self.adapter.send_gift("UserB", "Diamond", 50)
        self.assertEqual(g.payload["gift_name"], "Diamond")

        o = await self.adapter.send_order("ord_123", "UserC", "Váy Nữ", 1, 150000.0)
        self.assertEqual(o.payload["order_id"], "ord_123")

        l = await self.adapter.send_like(5)
        self.assertEqual(l.payload["like_count"], 5)

        self.assertEqual(len(self.received_events), 4)

    async def test_handle_webhook_payload_parsing(self):
        """Test parsing diverse webhook payload formats."""
        await self.adapter.connect("@shop_webhook")

        # Comment payload
        evt1 = await self.adapter.handle_webhook_payload({
            "event_type": "COMMENT",
            "user_name": "Thu Hà",
            "text": "Bao nhiêu tiền ạ?"
        })
        self.assertIsNotNone(evt1)
        self.assertEqual(evt1.event_type, EventType.COMMENT)

        # Order payload
        evt2 = await self.adapter.handle_webhook_payload({
            "type": "ORDER_PAID",
            "order_id": "ord_pay_99",
            "user_name": "Khách Vip",
            "product_name": "Set Đồ Bộ",
            "quantity": 1,
            "total_amount": 450000.0
        })
        self.assertIsNotNone(evt2)
        self.assertEqual(evt2.event_type, EventType.ORDER)

        # Unrecognized payload
        evt3 = await self.adapter.handle_webhook_payload({"event_type": "UNKNOWN_CUSTOM_TYPE"})
        self.assertIsNone(evt3)

    def test_verify_webhook_signature_hmac(self):
        """Test HMAC-SHA256 signature verification function with fail-closed anti-replay."""
        secret = "secret_tiktok_key_888"
        raw_body = json.dumps({"event_type": "ORDER", "order_id": "ord_test"}, ensure_ascii=False).encode("utf-8")
        now_ts = str(int(time.time()))
        valid_digest_with_ts = hmac.new(secret.encode("utf-8"), f"{now_ts}".encode("utf-8") + raw_body, hashlib.sha256).hexdigest()

        # 1. Valid signature with timestamp header (Standard TikTok Shop Webhook)
        headers = {"authorization": valid_digest_with_ts, "timestamp": now_ts}
        self.assertTrue(verify_tiktok_webhook_signature(raw_body, valid_digest_with_ts, now_ts, secret))
        self.assertTrue(self.adapter.verify_webhook_signature(raw_body, headers, secret))

        # 2. Signature with sha256= prefix and x-tts-timestamp
        headers_prefix = {"x-tts-signature": f"sha256={valid_digest_with_ts}", "x-tts-timestamp": now_ts}
        self.assertTrue(self.adapter.verify_webhook_signature(raw_body, headers_prefix, secret))

        # 3. Fail-Closed: Missing timestamp header is rejected by default (Anti-Replay)
        raw_digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
        headers_no_ts = {"authorization": raw_digest}
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, headers_no_ts, secret))

        # 4. Optional require_timestamp=False allows raw body signature
        self.assertTrue(verify_tiktok_webhook_signature(raw_body, raw_digest, None, secret, require_timestamp=False))

        # 5. Invalid signature rejected
        headers_bad = {"authorization": "0000000000000000000000000000000000000000000000000000000000000000", "timestamp": now_ts}
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, headers_bad, secret))

        # 6. Missing secret key rejected
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, headers, ""))

        # 7. Missing signature header rejected
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, {"timestamp": now_ts}, secret))

        # 8. Anti-replay expired timestamp (> 300s skew) rejected
        old_ts = str(int(time.time()) - 600)
        sig_old = hmac.new(secret.encode("utf-8"), f"{old_ts}".encode("utf-8") + raw_body, hashlib.sha256).hexdigest()
        headers_ts_expired = {"x-tts-signature": sig_old, "timestamp": old_ts}
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, headers_ts_expired, secret))

    async def test_handle_webhook_payload_with_enforced_signature(self):
        """Test handle_webhook_payload rejecting unauthorized calls when signature is enforced."""
        secret = "tiktok_secret_secure_123"
        payload = {"event_type": "ORDER", "order_id": "ord_sec_01", "total_amount": 100000}
        raw_body = json.dumps(payload).encode("utf-8")
        now_ts = str(int(time.time()))
        valid_sig = hmac.new(secret.encode("utf-8"), f"{now_ts}".encode("utf-8") + raw_body, hashlib.sha256).hexdigest()

        # Success with valid signature and timestamp
        evt = await self.adapter.handle_webhook_payload(
            payload=payload,
            raw_body=raw_body,
            headers={"authorization": valid_sig, "timestamp": now_ts},
            secret_key=secret,
            enforce_signature=True,
        )
        self.assertIsNotNone(evt)
        self.assertEqual(evt.event_type, EventType.ORDER)

        # Fails with PermissionError on missing timestamp header (Anti-Replay)
        with self.assertRaises(PermissionError):
            await self.adapter.handle_webhook_payload(
                payload=payload,
                raw_body=raw_body,
                headers={"authorization": valid_sig},  # missing timestamp
                secret_key=secret,
                enforce_signature=True,
            )

        # Fails with PermissionError on invalid signature
        with self.assertRaises(PermissionError):
            await self.adapter.handle_webhook_payload(
                payload=payload,
                raw_body=raw_body,
                headers={"authorization": "invalid_sig", "timestamp": now_ts},
                secret_key=secret,
                enforce_signature=True,
            )

        # Fails with PermissionError on missing headers
        with self.assertRaises(PermissionError):
            await self.adapter.handle_webhook_payload(
                payload=payload,
                raw_body=raw_body,
                headers=None,
                secret_key=secret,
                enforce_signature=True,
            )


if __name__ == "__main__":
    unittest.main()
