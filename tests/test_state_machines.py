"""
Unit tests for SCMD Auto Live v4.0 Multi-Dimensional Finite State Machines (FSM).
"""

import unittest
from autolive.domain.models.enums import (
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    OrderState,
)
from autolive.domain.state_machine import (
    ProductLifecycleFSM,
    IllegalProductLifecycleTransitionError,
    ProductPinFSM,
    IllegalPinTransitionError,
    ProductCommerceFSM,
    IllegalCommerceTransitionError,
    OrderFSM,
    IllegalOrderTransitionError,
)


class TestStateMachinesSprint2(unittest.TestCase):

    def test_product_lifecycle_fsm_valid_flow(self):
        """Test standard lifecycle: DRAFT -> READY -> QUEUED -> ACTIVE -> COMPLETED -> ARCHIVED."""
        state = ProductLifecycleState.DRAFT
        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.READY)
        self.assertEqual(state, ProductLifecycleState.READY)

        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.QUEUED)
        self.assertEqual(state, ProductLifecycleState.QUEUED)

        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.ACTIVE)
        self.assertEqual(state, ProductLifecycleState.ACTIVE)

        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.COMPLETED)
        self.assertEqual(state, ProductLifecycleState.COMPLETED)

        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.ARCHIVED)
        self.assertEqual(state, ProductLifecycleState.ARCHIVED)

    def test_product_lifecycle_fsm_illegal_transition(self):
        """Cannot jump from DRAFT directly to ACTIVE or COMPLETED."""
        with self.assertRaises(IllegalProductLifecycleTransitionError):
            ProductLifecycleFSM.transition(ProductLifecycleState.DRAFT, ProductLifecycleState.ACTIVE)

        with self.assertRaises(IllegalProductLifecycleTransitionError):
            ProductLifecycleFSM.transition(ProductLifecycleState.ARCHIVED, ProductLifecycleState.READY)

    def test_product_pin_fsm_valid_flow(self):
        """Test pin lifecycle: UNPINNED -> PIN_REQUESTED -> PINNED -> UNPIN_REQUESTED -> UNPINNED."""
        state = ProductPinState.UNPINNED
        state = ProductPinFSM.transition(state, ProductPinState.PIN_REQUESTED)
        self.assertEqual(state, ProductPinState.PIN_REQUESTED)

        state = ProductPinFSM.transition(state, ProductPinState.PINNED)
        self.assertEqual(state, ProductPinState.PINNED)

        state = ProductPinFSM.transition(state, ProductPinState.UNPIN_REQUESTED)
        self.assertEqual(state, ProductPinState.UNPIN_REQUESTED)

        state = ProductPinFSM.transition(state, ProductPinState.UNPINNED)
        self.assertEqual(state, ProductPinState.UNPINNED)

    def test_product_pin_fsm_illegal_transition(self):
        """Cannot jump from PINNED directly to PIN_REQUESTED."""
        with self.assertRaises(IllegalPinTransitionError):
            ProductPinFSM.transition(ProductPinState.PINNED, ProductPinState.PIN_REQUESTED)

    def test_commerce_fsm_valid_flow(self):
        """Test commerce flow: STANDARD_PRICE -> FLASH_SALE -> STANDARD_PRICE."""
        state = ProductCommerceState.STANDARD_PRICE
        state = ProductCommerceFSM.transition(state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(state, ProductCommerceState.FLASH_SALE)

        state = ProductCommerceFSM.transition(state, ProductCommerceState.STANDARD_PRICE)
        self.assertEqual(state, ProductCommerceState.STANDARD_PRICE)

    def test_order_fsm_valid_and_conversion_rules(self):
        """Test order lifecycle and confirmed conversion check."""
        state = OrderState.CREATED
        self.assertFalse(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.UNPAID)
        self.assertFalse(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.PAID)
        self.assertTrue(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.PACKED)
        self.assertTrue(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.SHIPPED)
        self.assertTrue(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.COMPLETED)
        self.assertTrue(OrderFSM.is_confirmed_conversion(state))

    def test_order_fsm_cancellation_and_terminal_states(self):
        """Cancelled orders cannot transition to PAID."""
        state = OrderState.UNPAID
        state = OrderFSM.transition(state, OrderState.CANCELLED)
        self.assertEqual(state, OrderState.CANCELLED)
        self.assertFalse(OrderFSM.is_confirmed_conversion(state))

        with self.assertRaises(IllegalOrderTransitionError):
            OrderFSM.transition(state, OrderState.PAID)


if __name__ == "__main__":
    unittest.main()
