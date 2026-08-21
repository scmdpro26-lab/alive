"""
LiveProductQueue: Multi-Product Queue Aggregate Root for Live Commerce Sessions.
Enforces single active pin invariant and safe queue rotations.
"""

from dataclasses import dataclass, field
from typing import List, Optional

from autolive.domain.models.enums import ProductLifecycleState, ProductPinState
from autolive.domain.models.live_product import LiveProduct


@dataclass(frozen=True)
class LiveProductQueue:
    """
    Manages the ordered sequence of products for a live broadcasting session.
    Guarantees that at most 1 product can hold the PINNED presentation state at any moment.
    """
    products: List[LiveProduct] = field(default_factory=list)
    active_product_id: Optional[str] = None
    pinned_product_id: Optional[str] = None

    @property
    def total_products(self) -> int:
        return len(self.products)

    def get_product(self, product_id: str) -> Optional[LiveProduct]:
        for p in self.products:
            if p.product_id == product_id:
                return p
        return None

    def get_active_product(self) -> Optional[LiveProduct]:
        if self.active_product_id:
            return self.get_product(self.active_product_id)
        return None

    def get_pinned_product(self) -> Optional[LiveProduct]:
        if self.pinned_product_id:
            return self.get_product(self.pinned_product_id)
        return None

    def enqueue(self, product: LiveProduct) -> "LiveProductQueue":
        """Adds a product to the end of the queue."""
        if any(p.product_id == product.product_id for p in self.products):
            raise ValueError(f"Product '{product.product_id}' is already in queue.")
        
        new_order = len(self.products) + 1
        queued_prod = product.with_lifecycle_state(ProductLifecycleState.QUEUED)
        queued_prod = dataclass_replace_order(queued_prod, new_order)
        
        new_list = list(self.products) + [queued_prod]
        active_id = self.active_product_id or (queued_prod.product_id if len(new_list) == 1 else None)
        return LiveProductQueue(
            products=new_list,
            active_product_id=active_id,
            pinned_product_id=self.pinned_product_id,
        )

    def activate_product(self, product_id: str) -> "LiveProductQueue":
        """Activates a specific product as current pitch focus, setting previous active to COMPLETED or QUEUED."""
        target = self.get_product(product_id)
        if not target:
            raise KeyError(f"Product '{product_id}' not found in queue.")

        updated_products = []
        for p in self.products:
            if p.product_id == product_id:
                updated_products.append(p.with_lifecycle_state(ProductLifecycleState.ACTIVE))
            elif p.lifecycle_state == ProductLifecycleState.ACTIVE:
                updated_products.append(p.with_lifecycle_state(ProductLifecycleState.COMPLETED))
            else:
                updated_products.append(p)

        return LiveProductQueue(
            products=updated_products,
            active_product_id=product_id,
            pinned_product_id=self.pinned_product_id,
        )

    def pin_product(self, product_id: str) -> "LiveProductQueue":
        """
        Pins product on screen.
        Enforces invariant: previous pinned product is automatically UNPINNED.
        """
        target = self.get_product(product_id)
        if not target:
            raise KeyError(f"Product '{product_id}' not found in queue.")

        updated_products = []
        for p in self.products:
            if p.product_id == product_id:
                updated_products.append(p.with_presentation_state(ProductPinState.PINNED))
            elif p.presentation_state == ProductPinState.PINNED:
                updated_products.append(p.with_presentation_state(ProductPinState.UNPINNED))
            else:
                updated_products.append(p)

        return LiveProductQueue(
            products=updated_products,
            active_product_id=self.active_product_id,
            pinned_product_id=product_id,
        )

    def unpin_product(self, product_id: str) -> "LiveProductQueue":
        """Unpins the currently pinned product."""
        updated_products = []
        for p in self.products:
            if p.product_id == product_id:
                updated_products.append(p.with_presentation_state(ProductPinState.UNPINNED))
            else:
                updated_products.append(p)

        new_pinned_id = None if self.pinned_product_id == product_id else self.pinned_product_id
        return LiveProductQueue(
            products=updated_products,
            active_product_id=self.active_product_id,
            pinned_product_id=new_pinned_id,
        )

    def update_product(self, updated_product: LiveProduct) -> "LiveProductQueue":
        """Drops in an updated LiveProduct entity into the queue."""
        new_list = [
            updated_product if p.product_id == updated_product.product_id else p
            for p in self.products
        ]
        return LiveProductQueue(
            products=new_list,
            active_product_id=self.active_product_id,
            pinned_product_id=self.pinned_product_id,
        )

    def next_queued_product(self) -> Optional[LiveProduct]:
        """Finds the next product in QUEUED state."""
        for p in self.products:
            if p.lifecycle_state == ProductLifecycleState.QUEUED:
                return p
        return None


def dataclass_replace_order(p: LiveProduct, order: int) -> LiveProduct:
    from dataclasses import replace
    return replace(p, queue_order=order)
