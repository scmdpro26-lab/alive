"""
CommercePlatformPort: Abstract Port for E-Commerce Platforms (TikTok Shop, Shopee, Simulator).
Strictly decouples domain core from platform-specific SDKs and Protobuf objects.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import time

from autolive.domain.models.enums import HighlightCapability


@dataclass(frozen=True)
class HighlightResult:
    """Explicit result of a product highlight / pin request."""
    capability: HighlightCapability
    product_id: str
    is_pinned: bool
    message: str
    timestamp: float = 0.0

    def __post_init__(self):
        if self.timestamp == 0.0:
            object.__setattr__(self, "timestamp", time.time())


@dataclass(frozen=True)
class ViewerCommentEvent:
    """
    Sanitized domain-level comment representation.
    Hard boundary: Protobuf objects must be stripped at the adapter layer before reaching Domain.
    """
    viewer_id: str
    nickname: str
    message: str
    timestamp: float
    badge: str = ""
    is_vip: bool = False


@dataclass(frozen=True)
class OrderWebhookPayload:
    """Normalized order event from platform webhook."""
    order_id: str
    product_id: str
    sku_id: str
    quantity: int
    total_amount_vnd: int
    buyer_nickname: str
    status: str  # CREATED, UNPAID, PAID, CANCELLED, REFUNDED
    timestamp: float
    signature_verified: bool = True


class CommercePlatformPort(ABC):
    """
    Abstract Port defining standard commerce operations.
    Both TikTokShopAdapter and SimulatedCommerceAdapter implement this contract.
    """

    @abstractmethod
    async def fetch_catalog(self) -> List[Dict[str, Any]]:
        """Fetch remote product catalog."""
        pass

    @abstractmethod
    async def sync_inventory(self, product_id: str, sku_id: str) -> int:
        """Fetch real-time remaining stock for SKU."""
        pass

    @abstractmethod
    async def request_product_highlight(self, product_id: str) -> HighlightResult:
        """
        Request platform to highlight/pin product.
        Returns HighlightResult resolving to SUPPORTED, UNSUPPORTED, PENDING_OPERATOR_ACTION, or FAILED.
        """
        pass

    @abstractmethod
    async def request_product_unpin(self, product_id: str) -> HighlightResult:
        """Request platform to unpin product."""
        pass

    @abstractmethod
    async def fetch_recent_orders(self, since_timestamp: float) -> List[OrderWebhookPayload]:
        """Periodic reconciliation with remote platform orders."""
        pass

    @abstractmethod
    async def start_event_listener(self) -> None:
        """Begin listening to live stream events."""
        pass

    @abstractmethod
    async def stop_event_listener(self) -> None:
        """Stop listening to live stream events."""
        pass
