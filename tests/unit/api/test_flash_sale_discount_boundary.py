import math
import unittest
from autolive.domain.models.enums import ProductCommerceState, ProductInventoryState
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.product_variant import ProductVariant
from autolive.policy.policy_guard import PolicyEngineGuard, PolicyDecision
from autolive.api.routes import handle_commerce_flash_sale
from autolive.app.lifecycle import system

class TestFlashSaleDiscountBoundary(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.guard = PolicyEngineGuard(operating_mode='AUTONOMOUS')
        self.prod = LiveProduct(
            product_id='SKU_TEST_01',
            name='Áo Thun Test',
            category='Thời Trang',
            base_price_vnd=1000000,
            floor_price_vnd=100000,
            variants=[ProductVariant('SKU_V1', 'V1', 'Black', price_vnd=1000000, stock=20)],
        )

    def test_invalid_discounts_are_denied(self):
        invalid_cases = [
            -100, -20, -1, 0, 0.1, 0.99,
            90.01, 91, 100, 999,
            None, '', 'invalid_string', float('nan'), float('inf'), -float('inf')
        ]
        for disc in invalid_cases:
            with self.subTest(discount=disc):
                res = self.guard.evaluate_flash_sale_proposal(self.prod, proposed_discount_percent=disc, duration_s=60)
                self.assertEqual(res.decision, PolicyDecision.DENY, f'Expected DENY for discount {disc}, got {res.decision}')
                self.assertFalse(self.guard.is_executable(res, operator_approved=True))

    def test_valid_discounts_are_allowed(self):
        valid_cases = [1, 1.0, 10, 50, 89.99, 90, '50', '90']
        for disc in valid_cases:
            with self.subTest(discount=disc):
                res = self.guard.evaluate_flash_sale_proposal(self.prod, proposed_discount_percent=disc, duration_s=60)
                self.assertEqual(res.decision, PolicyDecision.ALLOW, f'Expected ALLOW for discount {disc}, got {res.decision}')
                self.assertTrue(self.guard.is_executable(res, operator_approved=False))

    async def test_api_handle_commerce_flash_sale_boundary_and_no_side_effects(self):
        await system.queue_engine.enqueue_product(self.prod)
        await system.queue_engine.activate_product(self.prod.product_id)

        res_neg = await handle_commerce_flash_sale({
            'product_id': self.prod.product_id,
            'discount_percent': -20,
            'duration_s': 60,
            'operator_approved': True,
        })
        self.assertEqual(res_neg['status'], 'error')
        self.assertEqual(res_neg['code'], 400)
        self.assertEqual(res_neg['decision'], 'DENY')

        p_check = system.queue_engine.queue.get_product(self.prod.product_id)
        self.assertEqual(p_check.commerce_state, ProductCommerceState.STANDARD_PRICE)
        self.assertEqual(p_check.active_discount_percent, 0)
        self.assertEqual(p_check.current_selling_price_vnd, 1000000)

        res_valid = await handle_commerce_flash_sale({
            'product_id': self.prod.product_id,
            'discount_percent': 30,
            'duration_s': 60,
            'operator_approved': True,
        })
        self.assertEqual(res_valid['status'], 'success')
        self.assertEqual(res_valid['decision'], 'ALLOW')
        p_updated = system.queue_engine.queue.get_product(self.prod.product_id)
        self.assertEqual(p_updated.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(p_updated.active_discount_percent, 30)
        self.assertEqual(p_updated.current_selling_price_vnd, 700000)