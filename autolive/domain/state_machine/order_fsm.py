"""
Order Lifecycle Finite State Machine (FSM).
Enforces that only PAID orders can trigger conversion metrics and celebrations.
"""

from typing import Set, Dict
from autolive.domain.models.enums import OrderState


class IllegalOrderTransitionError(Exception):
    """Raised when an illegal order transition is attempted."""
    pass


class OrderFSM:
    """
    Manages order payment, packing, shipping, and cancellation states.
    Guarantees that conversion is confirmed only on PAID transition.
    """

    ALLOWED_TRANSITIONS: Dict[OrderState, Set[OrderState]] = {
        OrderState.CREATED: {OrderState.UNPAID, OrderState.PAID, OrderState.CANCELLED, OrderState.FAILED},
        OrderState.UNPAID: {OrderState.PAID, OrderState.CANCELLED, OrderState.FAILED},
        OrderState.PAID: {OrderState.PACKED, OrderState.REFUNDED, OrderState.CANCELLED},
        OrderState.PACKED: {OrderState.SHIPPED, OrderState.REFUNDED},
        OrderState.SHIPPED: {OrderState.COMPLETED, OrderState.REFUNDED},
        OrderState.COMPLETED: {OrderState.REFUNDED},
        OrderState.CANCELLED: set(),  # Terminal
        OrderState.REFUNDED: set(),   # Terminal
        OrderState.FAILED: set(),     # Terminal
    }

    @classmethod
    def can_transition(cls, current_state: OrderState, target_state: OrderState) -> bool:
        return target_state in cls.ALLOWED_TRANSITIONS.get(current_state, set())

    @classmethod
    def transition(cls, current_state: OrderState, target_state: OrderState) -> OrderState:
        if not cls.can_transition(current_state, target_state):
            raise IllegalOrderTransitionError(
                f"Illegal Order transition from '{current_state.value}' to '{target_state.value}'."
            )
        return target_state

    @classmethod
    def is_confirmed_conversion(cls, state: OrderState) -> bool:
        """Only PAID, PACKED, SHIPPED, and COMPLETED qualify as confirmed conversions."""
        return state in {OrderState.PAID, OrderState.PACKED, OrderState.SHIPPED, OrderState.COMPLETED}
