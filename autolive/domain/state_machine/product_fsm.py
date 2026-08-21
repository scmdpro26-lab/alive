"""
Product Lifecycle Finite State Machine (FSM) with Guard Transitions.
"""

from typing import Set, Dict, Tuple
from autolive.domain.models.enums import ProductLifecycleState


class IllegalProductLifecycleTransitionError(Exception):
    """Raised when an illegal transition is attempted in ProductLifecycleFSM."""
    pass


class ProductLifecycleFSM:
    """
    Guarantees valid lifecycle transitions for products participating in a live session.
    Valid transitions:
    - DRAFT -> READY (validation passed)
    - READY -> QUEUED (added to live product queue)
    - QUEUED -> ACTIVE (selected as primary pitch focus)
    - ACTIVE -> COMPLETED (pitch segment concluded)
    - COMPLETED -> QUEUED (re-pitched if needed)
    - QUEUED / ACTIVE / COMPLETED -> ARCHIVED (session ended)
    """

    ALLOWED_TRANSITIONS: Dict[ProductLifecycleState, Set[ProductLifecycleState]] = {
        ProductLifecycleState.DRAFT: {ProductLifecycleState.READY, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.READY: {ProductLifecycleState.QUEUED, ProductLifecycleState.ACTIVE, ProductLifecycleState.DRAFT, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.QUEUED: {ProductLifecycleState.ACTIVE, ProductLifecycleState.READY, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.ACTIVE: {ProductLifecycleState.COMPLETED, ProductLifecycleState.QUEUED, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.COMPLETED: {ProductLifecycleState.ACTIVE, ProductLifecycleState.QUEUED, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.ARCHIVED: set(),  # Terminal state
    }

    @classmethod
    def can_transition(cls, current_state: ProductLifecycleState, target_state: ProductLifecycleState) -> bool:
        if current_state == target_state:
            return True
        return target_state in cls.ALLOWED_TRANSITIONS.get(current_state, set())

    @classmethod
    def transition(cls, current_state: ProductLifecycleState, target_state: ProductLifecycleState) -> ProductLifecycleState:
        if not cls.can_transition(current_state, target_state):
            raise IllegalProductLifecycleTransitionError(
                f"Illegal ProductLifecycle transition from '{current_state.value}' to '{target_state.value}'."
            )
        return target_state
