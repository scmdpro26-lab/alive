"""
Real TikTok Live Adapter.
Connects to real-time TikTok Live rooms via Webcast client or Webhook/Event Gateway.
Dispatches canonical NormalizedEvents to EventBus and LiveBrain.
"""

import asyncio
import logging
from typing import Optional, Dict, Any, List

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.integrations.tiktok.base_source import TikTokEventSource

logger = logging.getLogger(__name__)


def verify_tiktok_webhook_signature(
    raw_body: bytes,
    signature: Optional[str] = None,
    timestamp: Optional[str] = None,
    secret_key: Optional[str] = None,
    headers: Optional[Dict[str, str]] = None,
    max_tolerance_s: float = 300.0,
    require_timestamp: bool = True,
) -> bool:
    """
    Verifies HMAC-SHA256 signature for incoming TikTok Shop Webhook requests.
    Supports TikTok Shop OpenAPI standard:
      - Header 'Authorization', 'X-Tts-Signature', or 'TikTok-Shop-Signature'
      - Anti-Replay Protection via 'Timestamp', 'X-Tts-Timestamp', or 'X-Timestamp'
      - Fail-Closed: Rejects requests missing timestamp header to prevent replay attacks.
    """
    import hmac
    import hashlib
    import time

    if not secret_key:
        return False

    headers = headers or {}
    # 1. Extract signature from argument or headers
    sig_header = (
        signature
        or headers.get("x-tts-signature")
        or headers.get("authorization")
        or headers.get("tiktok-shop-signature")
        or headers.get("x-signature")
        or ""
    ).strip()

    if not sig_header:
        logger.warning("TikTok Webhook rejected: missing signature header.")
        return False

    if sig_header.lower().startswith("sha256="):
        sig_header = sig_header[7:].strip()

    # 2. Fail-Closed Anti-Replay Timestamp Check
    ts_header = (
        timestamp
        or headers.get("timestamp")
        or headers.get("x-tts-timestamp")
        or headers.get("x-timestamp")
    )
    if not ts_header:
        if require_timestamp:
            logger.warning("TikTok Webhook rejected: missing mandatory timestamp header for anti-replay protection.")
            return False
    else:
        try:
            ts = float(ts_header)
            if abs(time.time() - ts) > max_tolerance_s:
                logger.warning(
                    f"TikTok Webhook rejected: timestamp skew too large ({abs(time.time() - ts):.1f}s > {max_tolerance_s}s)."
                )
                return False
        except (ValueError, TypeError):
            logger.warning(f"TikTok Webhook rejected: invalid timestamp header '{ts_header}'.")
            return False

    # 3. Constant-time digest verification
    # Digest A: key=secret, msg=timestamp + raw_body (TikTok Shop Standard)
    if ts_header:
        expected_with_ts = hmac.new(
            secret_key.encode("utf-8"),
            f"{ts_header}".encode("utf-8") + raw_body,
            hashlib.sha256
        ).hexdigest()
        if hmac.compare_digest(expected_with_ts.lower(), sig_header.lower()):
            return True

    # Digest B: key=secret, msg=raw_body (Fallback for raw-body signers with timestamp header)
    expected_raw = hmac.new(secret_key.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    if hmac.compare_digest(expected_raw.lower(), sig_header.lower()):
        return True

    logger.warning("TikTok Webhook rejected: HMAC-SHA256 signature mismatch.")
    return False


class RealTikTokLiveAdapter(TikTokEventSource):
    """
    Production-ready Real TikTok Live Adapter.
    Features:
      1. Direct TikTok Live Webcast Scraping (@unique_id) via TikTokLive client if installed.
      2. High-throughput Webhook & HTTP Ingress Gateway for Seller Open API / Webhook connectors.
      3. Automatic normalization into system-wide NormalizedEvent models.
      4. Live room telemetry tracking (viewer count, likes, events received).
    """

    def __init__(self):
        super().__init__()
        self.username: Optional[str] = None
        self.room_id: Optional[str] = None
        self.viewer_count: int = 0
        self.total_likes: int = 0
        self.events_received: int = 0
        self.connected_at: Optional[float] = None
        self._client = None
        self._scrape_task: Optional[asyncio.Task] = None
        self._is_running = False
        self._client_task: Optional[asyncio.Task] = None
        self._live_client: Optional[Any] = None

    def verify_webhook_signature(
        self,
        raw_body: bytes,
        headers: Dict[str, str],
        secret_key: Optional[str] = None,
        require_timestamp: bool = True,
    ) -> bool:
        """Helper method to verify HMAC-SHA256 signature on raw request body with anti-replay protection."""
        import os
        from autolive.app.config import AppConfig
        cfg = AppConfig()
        secret = secret_key or cfg.tiktok_webhook_secret or os.getenv("SCMD_TIKTOK_WEBHOOK_SECRET") or os.getenv("TIKTOK_APP_SECRET")
        return verify_tiktok_webhook_signature(
            raw_body=raw_body,
            headers=headers,
            secret_key=secret,
            require_timestamp=require_timestamp,
        )

    @property
    def connection_info(self) -> Dict[str, Any]:
        """Return real-time connection status and telemetry."""
        return {
            "connected": self._is_connected,
            "username": self.username,
            "room_id": self.room_id,
            "viewer_count": self.viewer_count,
            "total_likes": self.total_likes,
            "events_received": self.events_received,
        }

    async def connect(self, room_id_or_username: str) -> bool:
        """
        Connect to a real TikTok Live room.
        Accepts @username, username, or numeric room_id.
        """
        clean_user = room_id_or_username.strip().lstrip("@")
        if not clean_user:
            logger.warning("Cannot connect to TikTok Live: missing username or room_id.")
            return False

        self.username = f"@{clean_user}"
        self.room_id = clean_user

        # Check if TikTokLive python library is available
        try:
            from TikTokLive import TikTokLiveClient
            from TikTokLive.events import (
                CommentEvent,
                GiftEvent,
                LikeEvent,
                FollowEvent,
                ShareEvent,
                ViewerUpdateEvent,
            )

            client = TikTokLiveClient(unique_id=clean_user)
            self._live_client = client

            @client.on(CommentEvent)
            async def on_comment(event: CommentEvent):
                await self.ingest_comment(
                    user_name=event.user.nickname or event.user.unique_id,
                    text=event.comment,
                    user_id=str(event.user.user_id),
                )

            @client.on(GiftEvent)
            async def on_gift(event: GiftEvent):
                # Only process streak ends or non-streak gifts to avoid event storms
                if event.gift.streakable and not event.streak_finished:
                    return
                await self.ingest_gift(
                    user_name=event.user.nickname or event.user.unique_id,
                    gift_name=event.gift.name,
                    diamond_count=event.gift.diamond_count * (event.repeat_count or 1),
                    repeat_count=event.repeat_count or 1,
                    user_id=str(event.user.user_id),
                )

            @client.on(LikeEvent)
            async def on_like(event: LikeEvent):
                await self.ingest_likes(
                    user_name=event.user.nickname if event.user else "Viewer",
                    count=event.count or 1,
                    total=event.total,
                )

            @client.on(FollowEvent)
            async def on_follow(event: FollowEvent):
                await self.ingest_follow(
                    user_name=event.user.nickname or event.user.unique_id,
                    user_id=str(event.user.user_id),
                )

            @client.on(ShareEvent)
            async def on_share(event: ShareEvent):
                await self.ingest_share(
                    user_name=event.user.nickname or event.user.unique_id,
                    user_id=str(event.user.user_id),
                )

            @client.on(ViewerUpdateEvent)
            async def on_viewer_update(event: ViewerUpdateEvent):
                self.viewer_count = event.viewer_count

            # Start client in background task
            self._client_task = asyncio.create_task(client.start())
            self._is_connected = True
            logger.info(f"Real TikTok Live Client connected to {self.username} (Room: {self.room_id})")
            return True

        except ImportError:
            # TikTokLive package not installed; fallback to Webhook Ingress mode
            self._is_connected = True
            logger.info(
                f"TikTokLive client library not found. RealTikTokLiveAdapter initialized in "
                f"High-Speed Webhook Ingress Mode for {self.username} (listening on /api/tiktok/webhook)."
            )
            return True
        except Exception as e:
            logger.error(f"Failed to connect to TikTok Live room {self.username}: {e}", exc_info=True)
            self._is_connected = False
            return False

    async def disconnect(self) -> None:
        """Disconnect from live room."""
        if self._live_client:
            try:
                if hasattr(self._live_client, "stop"):
                    await self._live_client.stop()
            except Exception as e:
                logger.warning(f"Error stopping TikTok client: {e}")
            self._live_client = None

        if self._client_task and not self._client_task.done():
            self._client_task.cancel()
            try:
                await self._client_task
            except (asyncio.CancelledError, Exception):
                pass
            self._client_task = None

        self._is_connected = False
        logger.info(f"Real TikTok Live Adapter disconnected from {self.username}")

    # =========================================================================
    # EVENT NORMALIZATION & INGESTION
    # =========================================================================

    async def ingest_comment(self, user_name: str, text: str, user_id: str = "u_tiktok") -> NormalizedEvent:
        """Ingest real TikTok Live viewer comment."""
        self.events_received += 1
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={
                "user_id": user_id,
                "user_name": user_name,
                "text": text,
                "sentiment": "NEUTRAL",
            },
        )
        await self.emit_event(event)
        return event

    async def ingest_gift(
        self,
        user_name: str,
        gift_name: str,
        diamond_count: int = 1,
        repeat_count: int = 1,
        user_id: str = "u_tiktok",
    ) -> NormalizedEvent:
        """Ingest real TikTok Live viewer gift."""
        self.events_received += 1
        event = NormalizedEvent.create(
            event_type=EventType.GIFT,
            source=EventSourceType.TIKTOK,
            payload={
                "user_id": user_id,
                "user_name": user_name,
                "gift_name": gift_name,
                "gift_id": f"g_{gift_name.lower().replace(' ', '_')}",
                "diamond_count": diamond_count,
                "repeat_count": repeat_count,
            },
        )
        await self.emit_event(event)
        return event

    async def ingest_order(
        self,
        order_id: str,
        user_name: str,
        product_name: str,
        quantity: int = 1,
        total_amount: float = 0.0,
        product_id: str = "SKU001",
    ) -> NormalizedEvent:
        """Ingest real TikTok Shop confirmed order."""
        self.events_received += 1
        event = NormalizedEvent.create(
            event_type=EventType.ORDER,
            source=EventSourceType.TIKTOK,
            payload={
                "order_id": order_id,
                "user_id": "u_buyer",
                "user_name": user_name,
                "product_id": product_id,
                "product_name": product_name,
                "quantity": quantity,
                "total_amount": total_amount,
            },
        )
        await self.emit_event(event)
        return event

    async def ingest_likes(self, user_name: str, count: int = 1, total: Optional[int] = None) -> NormalizedEvent:
        """Ingest real TikTok Live likes."""
        self.events_received += 1
        if total is not None:
            self.total_likes = total
        else:
            self.total_likes += count

        event = NormalizedEvent.create(
            event_type=EventType.LIKE,
            source=EventSourceType.TIKTOK,
            payload={
                "user_id": "u_liker",
                "user_name": user_name,
                "like_count": count,
                "total_likes": self.total_likes,
            },
        )
        await self.emit_event(event)
        return event

    async def ingest_follow(self, user_name: str, user_id: str = "u_follower") -> NormalizedEvent:
        """Ingest live stream follow."""
        self.events_received += 1
        event = NormalizedEvent.create(
            event_type=EventType.FOLLOW,
            source=EventSourceType.TIKTOK,
            payload={"user_id": user_id, "user_name": user_name},
        )
        await self.emit_event(event)
        return event

    async def ingest_share(self, user_name: str) -> NormalizedEvent:
        """Ingest live stream share."""
        self.events_received += 1
        event = NormalizedEvent.create(
            event_type=EventType.SHARE,
            source=EventSourceType.TIKTOK,
            payload={"user_id": "u_sharer", "user_name": user_name},
        )
        await self.emit_event(event)
        return event

    async def ingest_product_pin(
        self,
        product_id: str,
        product_name: str = "",
        price: float = 0.0,
        sku_id: str = "",
        product_url: str = "",
        operator_name: str = "Host",
    ) -> NormalizedEvent:
        """Ingest real TikTok Live / TikTok Shop product pin event."""
        self.events_received += 1
        event = NormalizedEvent.create(
            event_type=EventType.PRODUCT_PINNED,
            source=EventSourceType.TIKTOK,
            payload={
                "product_id": product_id,
                "product_name": product_name,
                "price": price,
                "sku_id": sku_id,
                "product_url": product_url,
                "operator_name": operator_name,
            },
        )
        await self.emit_event(event)
        return event

    async def ingest_product_unpin(self, product_id: str = "") -> NormalizedEvent:
        """Ingest real TikTok Live product unpin event."""
        self.events_received += 1
        event = NormalizedEvent.create(
            event_type=EventType.PRODUCT_UNPINNED,
            source=EventSourceType.TIKTOK,
            payload={"product_id": product_id},
        )
        await self.emit_event(event)
        return event

    def verify_webhook_signature(
        self,
        raw_body: bytes,
        headers: Dict[str, str],
        secret_key: str,
        max_tolerance_s: float = 300.0,
    ) -> bool:
        """Verify signature via helper."""
        return verify_tiktok_webhook_signature(
            raw_body=raw_body,
            headers=headers,
            secret_key=secret_key,
            max_tolerance_s=max_tolerance_s,
        )

    async def handle_webhook_payload(
        self,
        payload: Dict[str, Any],
        raw_body: Optional[bytes] = None,
        headers: Optional[Dict[str, str]] = None,
        secret_key: Optional[str] = None,
        enforce_signature: bool = False,
    ) -> Optional[NormalizedEvent]:
        """
        High-throughput Webhook & HTTP ingress handler.
        Parses TikTok Shop Webhook JSON payloads with optional HMAC authentication.
        """
        # Signature Verification
        if enforce_signature or secret_key:
            if not raw_body or not headers:
                logger.error("TikTok Webhook verification failed: raw_body or headers missing.")
                raise PermissionError("Missing raw body or headers for webhook signature verification.")

            if not secret_key:
                logger.error("TikTok Webhook verification failed: secret_key not configured.")
                raise PermissionError("SCMD_TIKTOK_WEBHOOK_SECRET is required to accept webhooks.")

            if not self.verify_webhook_signature(raw_body, headers, secret_key):
                logger.error("TikTok Webhook verification failed: invalid HMAC-SHA256 signature.")
                raise PermissionError("Invalid TikTok Shop Webhook HMAC signature.")

        evt_type_str = str(payload.get("event_type", payload.get("type", "COMMENT"))).upper()
        user_name = payload.get("user_name", payload.get("nickname", payload.get("sender", "Khách Hàng")))
        text = payload.get("text", payload.get("message", payload.get("comment", "")))

        if evt_type_str in ("COMMENT", "CHAT"):
            return await self.ingest_comment(user_name=user_name, text=text)
        elif evt_type_str == "GIFT":
            return await self.ingest_gift(
                user_name=user_name,
                gift_name=payload.get("gift_name", "Rose"),
                diamond_count=int(payload.get("diamond_count", 1)),
                repeat_count=int(payload.get("repeat_count", 1)),
            )
        elif evt_type_str in ("ORDER", "PURCHASE", "ORDER_CREATED", "ORDER_PAID"):
            return await self.ingest_order(
                order_id=payload.get("order_id", f"ord_tt_{self.events_received + 1}"),
                user_name=user_name,
                product_name=payload.get("product_name", "Sản phẩm Live"),
                quantity=int(payload.get("quantity", 1)),
                total_amount=float(payload.get("total_amount", payload.get("amount", 0.0))),
                product_id=payload.get("product_id", "SKU001"),
            )
        elif evt_type_str in ("PRODUCT_PINNED", "PRODUCT_PIN", "PIN_PRODUCT", "PRODUCT_HIGHLIGHT", "HIGHLIGHT_PRODUCT"):
            return await self.ingest_product_pin(
                product_id=str(payload.get("product_id", payload.get("id", "PROD_01"))),
                product_name=str(payload.get("product_name", payload.get("name", ""))),
                price=float(payload.get("price", payload.get("price_vnd", 0.0))),
                sku_id=str(payload.get("sku_id", "")),
                product_url=str(payload.get("product_url", payload.get("url", ""))),
                operator_name=str(payload.get("operator_name", user_name)),
            )
        elif evt_type_str in ("PRODUCT_UNPINNED", "PRODUCT_UNPIN", "UNPIN_PRODUCT"):
            return await self.ingest_product_unpin(
                product_id=str(payload.get("product_id", payload.get("id", "")))
            )
        elif evt_type_str == "LIKE":
            return await self.ingest_likes(
                user_name=user_name,
                count=int(payload.get("count", 1)),
                total=payload.get("total_likes"),
            )
        elif evt_type_str == "FOLLOW":
            return await self.ingest_follow(user_name=user_name)
        elif evt_type_str == "SHARE":
            return await self.ingest_share(user_name=user_name)

        return None

    # =========================================================================
    # CONVENIENCE / INJECTION INTERFACE (COMPATIBILITY WITH TESTING SUITE)
    # =========================================================================

    async def send_product_pin(
        self,
        product_id: str,
        product_name: str = "",
        price: float = 0.0,
    ) -> NormalizedEvent:
        """Inject product pin event programmatically."""
        return await self.ingest_product_pin(
            product_id=product_id,
            product_name=product_name,
            price=price,
        )

    async def send_product_unpin(self, product_id: str = "") -> NormalizedEvent:
        """Inject product unpin event programmatically."""
        return await self.ingest_product_unpin(product_id=product_id)

    async def send_comment(self, user_name: str, text: str) -> NormalizedEvent:
        """Inject comment event programmatically."""
        return await self.ingest_comment(user_name=user_name, text=text)

    async def send_gift(self, user_name: str, gift_name: str, diamond_count: int = 1) -> NormalizedEvent:
        """Inject gift event programmatically."""
        return await self.ingest_gift(user_name=user_name, gift_name=gift_name, diamond_count=diamond_count)

    async def send_order(
        self,
        order_id: str,
        user_name: str,
        product_name: str,
        quantity: int = 1,
        total_amount: float = 0.0,
        product_id: str = "SKU001",
    ) -> NormalizedEvent:
        """Inject order event programmatically."""
        return await self.ingest_order(
            order_id=order_id,
            user_name=user_name,
            product_name=product_name,
            quantity=quantity,
            total_amount=total_amount,
            product_id=product_id,
        )

    async def send_like(self, count: int = 1) -> NormalizedEvent:
        """Inject like event programmatically."""
        return await self.ingest_likes(user_name="Viewer", count=count)
