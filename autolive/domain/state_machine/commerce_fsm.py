"""
Product Commerce (Pricing & Promotion) Finite State Machine (FSM).
"""

from typing import Set, Dict
from autolive.domain.models.enums import ProductCommerceState


class IllegalCommerceTransitionError(Exception):
    """Raised when an illegal commercial transition is attempted."""
    pass


class ProductCommerceFSM:
    """
    Manages promotional lifecycle and pricing tiers.
    Valid transitions:
    - STANDARD_PRICE -> PROMOTION_SCHEDULED / FLASH_SALE / CLEARANCE_DROP
    - PROMOTION_SCHEDULED -> FLASH_SALE / STANDARD_PRICE
    - FLASH_SALE -> STANDARD_PRICE / CLEARANCE_DROP
    - CLEARANCE_DROP -> STANDARD_PRICE
    """

    ALLOWED_TRANSITIONS: Dict[ProductCommerceState, Set[ProductCommerceState]] = {
        ProductCommerceState.STANDARD_PRICE: {
            ProductCommerceState.PROMOTION_SCHEDULED,
            ProductCommerceState.FLASH_SALE,
            ProductCommerceState.CLEARANCE_DROP,
        },
        ProductCommerceState.PROMOTION_SCHEDULED: {
            ProductCommerceState.FLASH_SALE,
            ProductCommerceState.STANDARD_PRICE,
        },
        ProductCommerceState.FLASH_SALE: {
            ProductCommerceState.STANDARD_PRICE,
            ProductCommerceState.CLEARANCE_DROP,
        },
        ProductCommerceState.CLEARANCE_DROP: {
            ProductCommerceState.STANDARD_PRICE,
        },
    }

    @classmethod
    def can_transition(cls, current_state: ProductCommerceState, target_state: ProductCommerceState) -> bool:
        if current_state == target_state:
            return True
        return target_state in cls.ALLOWED_TRANSITIONS.get(current_state, set())

    @classmethod
    def transition(cls, current_state: ProductCommerceState, target_state: ProductCommerceState) -> ProductCommerceState:
        if not cls.can_transition(current_state, target_state):
            raise IllegalCommerceTransitionError(
                f"Illegal Commerce transition from '{current_state.value}' to '{target_state.value}'."
            )
        return target_state
