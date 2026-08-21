"""
LiveProduct Aggregate Root with Multi-Dimensional States & Invariant Enforcements.
"""

from dataclasses import dataclass, field, replace
from typing import List, Optional

from autolive.domain.models.enums import (
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
)
from autolive.domain.models.product_variant import ProductVariant
from autolive.domain.models.product_content import ProductContent
from autolive.domain.models.product_script import ProductScript
from autolive.domain.models.product_metrics import ProductMetrics


@dataclass(frozen=True)
class LiveProduct:
    """
    LiveProduct Domain Entity & Aggregate Root.
    Possesses 4 independent multi-dimensional states to eliminate flat state anti-patterns.
    """
    product_id: str
    name: str
    category: str
    base_price_vnd: int
    floor_price_vnd: int
    variants: List[ProductVariant] = field(default_factory=list)
    content: Optional[ProductContent] = None
    script: Optional[ProductScript] = None
    metrics: ProductMetrics = field(default_factory=ProductMetrics)

    # 4 Multi-Dimensional States
    lifecycle_state: ProductLifecycleState = ProductLifecycleState.READY
    presentation_state: ProductPinState = ProductPinState.UNPINNED
    commerce_state: ProductCommerceState = ProductCommerceState.STANDARD_PRICE
    inventory_state: ProductInventoryState = ProductInventoryState.IN_STOCK
    queue_order: int = 0
    active_discount_percent: int = 0

    def __post_init__(self):
        if self.base_price_vnd < 0:
            raise ValueError(f"base_price_vnd cannot be negative: {self.base_price_vnd}")
        if self.floor_price_vnd < 0:
            raise ValueError(f"floor_price_vnd cannot be negative: {self.floor_price_vnd}")
        if self.floor_price_vnd > self.base_price_vnd:
            raise ValueError(f"floor_price_vnd ({self.floor_price_vnd}) cannot exceed base_price_vnd ({self.base_price_vnd})")

    @property
    def total_stock(self) -> int:
        """Sum of all variant stocks."""
        return sum(v.stock for v in self.variants)

    @property
    def available_stock(self) -> int:
        """Sum of all variant available stocks."""
        return sum(v.available_stock for v in self.variants)

    @property
    def is_in_stock(self) -> bool:
        return self.available_stock > 0

    def get_variant(self, sku_id: str) -> Optional[ProductVariant]:
        """Lookup variant by SKU ID."""
        for v in self.variants:
            if v.sku_id == sku_id:
                return v
        return None

    @property
    def current_selling_price_vnd(self) -> int:
        """Calculates current selling price considering active discount percent."""
        if self.commerce_state in (ProductCommerceState.FLASH_SALE, ProductCommerceState.CLEARANCE_DROP) and self.active_discount_percent > 0:
            discounted = self.base_price_vnd * (100 - self.active_discount_percent) // 100
            return max(self.floor_price_vnd, discounted)
        return self.base_price_vnd

    @property
    def is_pinned(self) -> bool:
        return self.presentation_state == ProductPinState.PINNED

    @property
    def is_active(self) -> bool:
        return self.lifecycle_state == ProductLifecycleState.ACTIVE

    def with_lifecycle_state(self, new_state: ProductLifecycleState) -> "LiveProduct":
        return replace(self, lifecycle_state=new_state)

    def with_presentation_state(self, new_state: ProductPinState) -> "LiveProduct":
        return replace(self, presentation_state=new_state)

    def with_commerce_state(self, new_state: ProductCommerceState, discount_percent: int = 0) -> "LiveProduct":
        return replace(self, commerce_state=new_state, active_discount_percent=discount_percent)

    def with_inventory_state(self, new_state: ProductInventoryState) -> "LiveProduct":
        return replace(self, inventory_state=new_state)

    def with_stock_decrement(self, sku_id: str, quantity: int = 1) -> "LiveProduct":
        """Decrements stock of a specific SKU variant safely and updates inventory state."""
        updated_variants = []
        for v in self.variants:
            if v.sku_id == sku_id:
                new_stock = max(0, v.stock - quantity)
                updated_variants.append(replace(v, stock=new_stock))
            else:
                updated_variants.append(v)
        
        new_total_available = sum(v.available_stock for v in updated_variants)
        new_inv_state = ProductInventoryState.IN_STOCK
        if new_total_available == 0:
            new_inv_state = ProductInventoryState.SOLD_OUT
        elif new_total_available <= 5:
            new_inv_state = ProductInventoryState.LOW_STOCK

        return replace(self, variants=updated_variants, inventory_state=new_inv_state)

    def with_metrics(self, new_metrics: ProductMetrics) -> "LiveProduct":
        return replace(self, metrics=new_metrics)
