"""
SCMD Auto Live v4.0 Finite State Machines Package.
"""

from autolive.domain.state_machine.product_fsm import (
    ProductLifecycleFSM,
    IllegalProductLifecycleTransitionError,
)
from autolive.domain.state_machine.pin_fsm import (
    ProductPinFSM,
    IllegalPinTransitionError,
)
from autolive.domain.state_machine.commerce_fsm import (
    ProductCommerceFSM,
    IllegalCommerceTransitionError,
)
from autolive.domain.state_machine.order_fsm import (
    OrderFSM,
    IllegalOrderTransitionError,
)

__all__ = [
    "ProductLifecycleFSM",
    "IllegalProductLifecycleTransitionError",
    "ProductPinFSM",
    "IllegalPinTransitionError",
    "ProductCommerceFSM",
    "IllegalCommerceTransitionError",
    "OrderFSM",
    "IllegalOrderTransitionError",
]
