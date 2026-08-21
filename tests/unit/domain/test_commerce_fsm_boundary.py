import asyncio
import unittest
from autolive.domain.models.enums import ProductCommerceState
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.product_variant import ProductVariant
from autolive.domain.state_machine.commerce_fsm import ProductCommerceFSM, IllegalCommerceTransitionError
from autolive.api.routes import handle_commerce_flash_sale
from autolive.app.lifecycle import system

class TestCommerceFSMBoundary(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.prod = LiveProduct(
            product_id='SKU_FSM_PROD',
            name='Áo FSM Test',
            category='Thời Trang',
            base_price_vnd=500000,
            floor_price_vnd=100000,
            variants=[ProductVariant('SKU_F1', 'F1', 'Black', price_vnd=500000, stock=20)],
        )

    def test_all_fsm_transitions_and_strict_rejections(self):
        # 1. Valid self-transitions (Idempotency & Update)
        for st in [
            ProductCommerceState.STANDARD_PRICE,
            ProductCommerceState.PROMOTION_SCHEDULED,
            ProductCommerceState.FLASH_SALE,
            ProductCommerceState.CLEARANCE_DROP,
        ]:
            with self.subTest(self_transition=st):
                result = ProductCommerceFSM.transition(st, st)
                self.assertEqual(result, st)

        # 2. Valid standard flows
        self.assertEqual(
            ProductCommerceFSM.transition(ProductCommerceState.STANDARD_PRICE, ProductCommerceState.FLASH_SALE),
            ProductCommerceState.FLASH_SALE
        )
        self.assertEqual(
            ProductCommerceFSM.transition(ProductCommerceState.FLASH_SALE, ProductCommerceState.CLEARANCE_DROP),
            ProductCommerceState.CLEARANCE_DROP
        )
        self.assertEqual(
            ProductCommerceFSM.transition(ProductCommerceState.CLEARANCE_DROP, ProductCommerceState.STANDARD_PRICE),
            ProductCommerceState.STANDARD_PRICE
        )

        # 3. Invalid transitions MUST be rejected
        invalid_pairs = [
            (ProductCommerceState.CLEARANCE_DROP, ProductCommerceState.FLASH_SALE),
            (ProductCommerceState.CLEARANCE_DROP, ProductCommerceState.PROMOTION_SCHEDULED),
        ]
        for src, dst in invalid_pairs:
            with self.subTest(src=src, dst=dst):
                with self.assertRaises(IllegalCommerceTransitionError):
                    ProductCommerceFSM.transition(src, dst)

    async def test_flash_sale_activation_update_extend_and_no_side_effect_duplication(self):
        if not system.queue_engine.queue.get_product('SKU_FSM_PROD'):
            await system.queue_engine.enqueue_product(self.prod)
        await system.queue_engine.activate_product('SKU_FSM_PROD')

        # 1. Activate Flash Sale at 20%
        res1 = await handle_commerce_flash_sale({
            'product_id': 'SKU_FSM_PROD',
            'discount_percent': 20,
            'duration_s': 60,
            'operator_approved': True,
        })
        self.assertEqual(res1['status'], 'success')
        self.assertEqual(res1['new_price_vnd'], 400000)
        p1 = system.queue_engine.queue.get_product('SKU_FSM_PROD')
        self.assertEqual(p1.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(p1.active_discount_percent, 20)

        # 2. Update Flash Sale discount: 20% -> 40% (FLASH_SALE -> FLASH_SALE)
        res2 = await handle_commerce_flash_sale({
            'product_id': 'SKU_FSM_PROD',
            'discount_percent': 40,
            'duration_s': 60,
            'operator_approved': True,
        })
        self.assertEqual(res2['status'], 'success')
        self.assertEqual(res2['new_price_vnd'], 300000)
        p2 = system.queue_engine.queue.get_product('SKU_FSM_PROD')
        self.assertEqual(p2.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(p2.active_discount_percent, 40)

        # 3. Extend duration / Repeat identical request (Idempotency)
        res3 = await handle_commerce_flash_sale({
            'product_id': 'SKU_FSM_PROD',
            'discount_percent': 40,
            'duration_s': 120,
            'operator_approved': True,
        })
        self.assertEqual(res3['status'], 'success')
        self.assertEqual(res3['new_price_vnd'], 300000)
        p3 = system.queue_engine.queue.get_product('SKU_FSM_PROD')
        self.assertEqual(p3.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(p3.active_discount_percent, 40)

    async def test_concurrent_flash_sale_updates(self):
        if not system.queue_engine.queue.get_product('SKU_FSM_PROD'):
            await system.queue_engine.enqueue_product(self.prod)
        await system.queue_engine.activate_product('SKU_FSM_PROD')

        results = await asyncio.gather(
            handle_commerce_flash_sale({'product_id': 'SKU_FSM_PROD', 'discount_percent': 30, 'operator_approved': True}),
            handle_commerce_flash_sale({'product_id': 'SKU_FSM_PROD', 'discount_percent': 50, 'operator_approved': True}),
            return_exceptions=True
        )
        self.assertEqual(results[0]['status'], 'success')
        self.assertEqual(results[1]['status'], 'success')
        p_final = system.queue_engine.queue.get_product('SKU_FSM_PROD')
        self.assertEqual(p_final.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertIn(p_final.active_discount_percent, (30, 50))