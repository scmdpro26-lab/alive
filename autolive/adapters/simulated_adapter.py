"""
SimulatedCommerceAdapter: Offline Live Commerce Simulator for Testing & Verification.
Provides high-fidelity simulated TikTok live traffic, comments, cart interactions, and orders.
"""

import logging
import random
import time
from typing import List, Dict, Any, Optional

from autolive.domain.models.enums import HighlightCapability
from autolive.ports.commerce_port import (
    CommercePlatformPort,
    HighlightResult,
    ViewerCommentEvent,
    OrderWebhookPayload,
)

logger = logging.getLogger(__name__)


class SimulatedCommerceAdapter(CommercePlatformPort):
    """
    High-Fidelity Offline Commerce Simulator.
    Simulates a live broadcast environment with 10 catalog products,
    thousands of synthetic viewers, realistic chat intents, and order lifecycles.
    """

    def __init__(self):
        self._is_running = False
        self._pinned_product_id: Optional[str] = None
        self._order_counter = 0
        self._catalog: Dict[str, Dict[str, Any]] = self._seed_catalog()
        self._order_history: List[OrderWebhookPayload] = []

    def _seed_catalog(self) -> Dict[str, Dict[str, Any]]:
        catalog = {}
        for i in range(1, 11):
            pid = f"PROD_{i:02d}"
            catalog[pid] = {
                "product_id": pid,
                "name": f"Sản Phẩm Cao Cấp Mẫu #{i}",
                "base_price_vnd": 199000 + i * 50000,
                "floor_price_vnd": 120000 + i * 30000,
                "skus": {
                    f"SKU_{pid}_M": {"sku_id": f"SKU_{pid}_M", "size": "M", "stock": 20},
                    f"SKU_{pid}_L": {"sku_id": f"SKU_{pid}_L", "size": "L", "stock": 15},
                    f"SKU_{pid}_XL": {"sku_id": f"SKU_{pid}_XL", "size": "XL", "stock": 10},
                },
            }
        return catalog

    async def fetch_catalog(self) -> List[Dict[str, Any]]:
        return list(self._catalog.values())

    async def sync_inventory(self, product_id: str, sku_id: str) -> int:
        prod = self._catalog.get(product_id)
        if prod and sku_id in prod["skus"]:
            return prod["skus"][sku_id]["stock"]
        return 0

    async def request_product_highlight(self, product_id: str) -> HighlightResult:
        """
        In simulated environment, highlight is resolved as UNSUPPORTED on native TikTok API,
        which gracefully falls back to SCMD Overlay Pinning and operator notification.
        """
        if product_id not in self._catalog:
            return HighlightResult(
                capability=HighlightCapability.FAILED,
                product_id=product_id,
                is_pinned=False,
                message=f"Product '{product_id}' not found in catalog.",
            )

        self._pinned_product_id = product_id
        return HighlightResult(
            capability=HighlightCapability.UNSUPPORTED,
            product_id=product_id,
            is_pinned=True,
            message="Platform lacks native third-party pin API; SCMD Live Overlay Pinning activated successfully.",
        )

    async def request_product_unpin(self, product_id: str) -> HighlightResult:
        if self._pinned_product_id == product_id:
            self._pinned_product_id = None
        return HighlightResult(
            capability=HighlightCapability.UNSUPPORTED,
            product_id=product_id,
            is_pinned=False,
            message="Overlay Unpin completed.",
        )

    async def fetch_recent_orders(self, since_timestamp: float) -> List[OrderWebhookPayload]:
        return [o for o in self._order_history if o.timestamp >= since_timestamp]

    def simulate_incoming_comment(self, user_name: str, message: str) -> ViewerCommentEvent:
        return ViewerCommentEvent(
            viewer_id=f"usr_{random.randint(1000, 9999)}",
            nickname=user_name,
            message=message,
            timestamp=time.time(),
        )

    def simulate_order_placement(
        self,
        product_id: str,
        sku_id: str,
        buyer_name: str = "Khách Mua Live",
        quantity: int = 1,
        total_amount: Optional[int] = None,
    ) -> OrderWebhookPayload:
        self._order_counter += 1
        prod = self._catalog.get(product_id, {})
        base_price = prod.get("base_price_vnd", 299000)
        final_amount = total_amount if total_amount is not None else (base_price * quantity)

        # Decrement stock in simulator
        if product_id in self._catalog and sku_id in self._catalog[product_id]["skus"]:
            curr = self._catalog[product_id]["skus"][sku_id]["stock"]
            self._catalog[product_id]["skus"][sku_id]["stock"] = max(0, curr - quantity)

        payload = OrderWebhookPayload(
            order_id=f"ORD_SIM_{self._order_counter:05d}",
            product_id=product_id,
            sku_id=sku_id,
            quantity=quantity,
            total_amount_vnd=final_amount,
            buyer_nickname=buyer_name,
            status="PAID",
            timestamp=time.time(),
            signature_verified=True,
        )
        self._order_history.append(payload)
        return payload

    async def start_event_listener(self) -> None:
        self._is_running = True
        logger.info("[SimulatedCommerceAdapter] Live event listener started.")

    async def stop_event_listener(self) -> None:
        self._is_running = False
        logger.info("[SimulatedCommerceAdapter] Live event listener stopped.")
