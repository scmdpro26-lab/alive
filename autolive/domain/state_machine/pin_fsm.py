"""
Product Presentation (Pin) Finite State Machine (FSM).
Controls overlay card rendering and platform highlight lifecycle.
"""

from typing import Set, Dict
from autolive.domain.models.enums import ProductPinState


class IllegalPinTransitionError(Exception):
    """Raised when an illegal transition is attempted in ProductPinFSM."""
    pass


class ProductPinFSM:
    """
    Manages in-stream visual card pinning state transitions.
    Valid transitions:
    - UNPINNED -> PIN_REQUESTED (operator or AI triggers pin request)
    - PIN_REQUESTED -> PINNED (overlay ACK received or platform success)
    - PIN_REQUESTED -> UNPINNED (pin request rejected or failed)
    - PINNED -> UNPIN_REQUESTED (unpin requested)
    - UNPIN_REQUESTED -> UNPINNED (unpin ACK received)
    """

    ALLOWED_TRANSITIONS: Dict[ProductPinState, Set[ProductPinState]] = {
        ProductPinState.UNPINNED: {ProductPinState.PIN_REQUESTED, ProductPinState.PINNED},
        ProductPinState.PIN_REQUESTED: {ProductPinState.PINNED, ProductPinState.UNPINNED},
        ProductPinState.PINNED: {ProductPinState.UNPIN_REQUESTED, ProductPinState.UNPINNED},
        ProductPinState.UNPIN_REQUESTED: {ProductPinState.UNPINNED, ProductPinState.PINNED},
    }

    @classmethod
    def can_transition(cls, current_state: ProductPinState, target_state: ProductPinState) -> bool:
        if current_state == target_state:
            return True
        return target_state in cls.ALLOWED_TRANSITIONS.get(current_state, set())

    @classmethod
    def transition(cls, current_state: ProductPinState, target_state: ProductPinState) -> ProductPinState:
        if not cls.can_transition(current_state, target_state):
            raise IllegalPinTransitionError(
                f"Illegal Pin transition from '{current_state.value}' to '{target_state.value}'."
            )
        return target_state
