"""
ProductQueueEngine: Thread-Safe State & Lifecycle Manager for Live Product Queues.
Coordinates queue operations with FSMs and dispatches domain events to LiveEventBus.
"""

import asyncio
import logging
from typing import Optional, List, Dict, Any

from autolive.domain.models.enums import (
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
)
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.live_queue import LiveProductQueue
from autolive.domain.state_machine import (
    ProductLifecycleFSM,
    ProductPinFSM,
    ProductCommerceFSM,
)
from autolive.domain.bus import LiveEventBus, LiveEvent, EventCategory

logger = logging.getLogger(__name__)


class ProductQueueEngine:
    """
    Manages live broadcasting product queue, active pitch rotation,
    pinning lifecycle, and synchronization with LiveEventBus.
    """

    def __init__(self, event_bus: Optional[LiveEventBus] = None):
        self._queue = LiveProductQueue()
        self._event_bus = event_bus or LiveEventBus()
        self._lock = asyncio.Lock()

    @property
    def queue(self) -> LiveProductQueue:
        return self._queue

    async def enqueue_product(self, product: LiveProduct) -> LiveProduct:
        async with self._lock:
            # Validate lifecycle transition: READY -> QUEUED
            if product.lifecycle_state == ProductLifecycleState.READY:
                product = product.with_lifecycle_state(ProductLifecycleState.QUEUED)
            
            self._queue = self._queue.enqueue(product)
            logger.info(f"[ProductQueueEngine] Enqueued product '{product.product_id}' (#{product.queue_order})")

            await self._emit_event(
                event_type="PRODUCT_QUEUED",
                aggregate_id=product.product_id,
                payload={"product_id": product.product_id, "name": product.name, "queue_order": product.queue_order},
            )
            return product

    async def activate_product(self, product_id: str) -> LiveProduct:
        async with self._lock:
            target = self._queue.get_product(product_id)
            if not target:
                raise KeyError(f"Product '{product_id}' not found in queue.")

            # Validate FSM transition (idempotent if already ACTIVE)
            if target.lifecycle_state != ProductLifecycleState.ACTIVE:
                ProductLifecycleFSM.transition(target.lifecycle_state, ProductLifecycleState.ACTIVE)

            self._queue = self._queue.activate_product(product_id)
            active_prod = self._queue.get_active_product()
            logger.info(f"[ProductQueueEngine] Activated pitch focus on product '{product_id}'")

            await self._emit_event(
                event_type="PRODUCT_ACTIVATED",
                aggregate_id=product_id,
                payload={"product_id": product_id, "name": active_prod.name, "price_vnd": active_prod.current_selling_price_vnd},
            )
            return active_prod

    async def pin_product(self, product_id: str) -> LiveProduct:
        async with self._lock:
            target = self._queue.get_product(product_id)
            if not target:
                raise KeyError(f"Product '{product_id}' not found in queue.")

            if target.inventory_state == ProductInventoryState.SOLD_OUT or target.available_stock == 0:
                raise ValueError(f"Cannot pin SOLD_OUT product '{product_id}'.")

            # Validate Pin FSM
            ProductPinFSM.transition(target.presentation_state, ProductPinState.PINNED)

            old_pinned_id = self._queue.pinned_product_id
            self._queue = self._queue.pin_product(product_id)
            pinned_prod = self._queue.get_pinned_product()
            logger.info(f"[ProductQueueEngine] PINNED product '{product_id}' on live stream (replaces '{old_pinned_id}')")

            await self._emit_event(
                event_type="PRODUCT_PINNED",
                aggregate_id=product_id,
                payload={
                    "product_id": product_id,
                    "name": pinned_prod.name,
                    "price_vnd": pinned_prod.current_selling_price_vnd,
                    "base_price_vnd": pinned_prod.base_price_vnd,
                    "is_pinned": True,
                    "old_pinned_id": old_pinned_id,
                },
            )
            return pinned_prod

    async def unpin_product(self, product_id: str) -> Optional[LiveProduct]:
        async with self._lock:
            target = self._queue.get_product(product_id)
            if not target:
                return None

            ProductPinFSM.transition(target.presentation_state, ProductPinState.UNPINNED)
            self._queue = self._queue.unpin_product(product_id)
            logger.info(f"[ProductQueueEngine] UNPINNED product '{product_id}'")

            await self._emit_event(
                event_type="PRODUCT_UNPINNED",
                aggregate_id=product_id,
                payload={"product_id": product_id, "is_pinned": False},
            )
            return self._queue.get_product(product_id)

    async def apply_flash_sale(self, product_id: str, discount_percent: int) -> LiveProduct:
        async with self._lock:
            target = self._queue.get_product(product_id)
            if not target:
                raise KeyError(f"Product '{product_id}' not found.")

            ProductCommerceFSM.transition(target.commerce_state, ProductCommerceState.FLASH_SALE)
            updated = target.with_commerce_state(ProductCommerceState.FLASH_SALE, discount_percent=discount_percent)
            self._queue = self._queue.update_product(updated)

            await self._emit_event(
                event_type="PRICE_FLASH_DROPPED",
                aggregate_id=product_id,
                payload={
                    "product_id": product_id,
                    "discount_percent": discount_percent,
                    "new_price_vnd": updated.current_selling_price_vnd,
                },
            )
            return updated

    async def rotate_to_next_product(self) -> Optional[LiveProduct]:
        """Automatically transitions current active to COMPLETED and activates next QUEUED product."""
        async with self._lock:
            next_prod = self._queue.next_queued_product()
            if not next_prod:
                logger.info("[ProductQueueEngine] No remaining queued products for rotation.")
                return None

            # Unpin old if needed
            if self._queue.pinned_product_id:
                self._queue = self._queue.unpin_product(self._queue.pinned_product_id)

            self._queue = self._queue.activate_product(next_prod.product_id)
            active_prod = self._queue.get_active_product()
            logger.info(f"[ProductQueueEngine] Rotated to next product: '{active_prod.name}'")

            await self._emit_event(
                event_type="PRODUCT_ROTATED",
                aggregate_id=active_prod.product_id,
                payload={"new_active_product_id": active_prod.product_id, "name": active_prod.name},
            )
            return active_prod

    async def update_product_state(self, updated_product: LiveProduct) -> LiveProduct:
        """Safely updates product domain state under engine lock."""
        async with self._lock:
            self._queue = self._queue.update_product(updated_product)
            return updated_product

    async def record_order(self, product_id: str, sku_id: str, quantity: int, total_amount_vnd: int) -> Optional[LiveProduct]:
        """Decrements variant stock and updates revenue metrics safely under lock."""
        async with self._lock:
            prod = self._queue.get_product(product_id)
            if not prod:
                return None
            updated = prod.with_stock_decrement(sku_id, quantity)
            updated = updated.with_metrics(updated.metrics.with_order_paid(total_amount_vnd))
            self._queue = self._queue.update_product(updated)
            return updated

    async def _emit_event(self, event_type: str, aggregate_id: str, payload: Dict[str, Any]) -> None:
        if self._event_bus:
            event = LiveEvent.create(
                event_type=event_type,
                category=EventCategory.DOMAIN_EVENT,
                producer="ProductQueueEngine",
                source="SCMD_CORE",
                aggregate_type="PRODUCT",
                aggregate_id=aggregate_id,
                payload=payload,
            )
            await self._event_bus.publish(event)
