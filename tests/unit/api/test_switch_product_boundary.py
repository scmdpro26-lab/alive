import asyncio
import unittest
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.product_variant import ProductVariant
from autolive.api.routes import handle_switch_product
from autolive.app.lifecycle import system

class TestSwitchProductBoundary(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.prodA = LiveProduct(
            product_id='SKU_SW_A',
            name='Sản Phẩm Switch A',
            category='Thời Trang',
            base_price_vnd=200000,
            floor_price_vnd=150000,
            variants=[ProductVariant('SKU_A1', 'A1', 'Red', price_vnd=200000, stock=10)],
        )
        self.prodB = LiveProduct(
            product_id='SKU_SW_B',
            name='Sản Phẩm Switch B',
            category='Thời Trang',
            base_price_vnd=300000,
            floor_price_vnd=200000,
            variants=[ProductVariant('SKU_B1', 'B1', 'Blue', price_vnd=300000, stock=15)],
        )
        if not system.queue_engine.queue.get_product('SKU_SW_A'):
            await system.queue_engine.enqueue_product(self.prodA)
        if not system.queue_engine.queue.get_product('SKU_SW_B'):
            await system.queue_engine.enqueue_product(self.prodB)
        await handle_switch_product('SKU_SW_A')

    async def test_nonexistent_and_malformed_skus_are_rejected_with_zero_side_effects(self):
        initial_active = system.state.current_product_id
        initial_name = system.state.product_name

        invalid_cases = [
            'NON_EXISTENT_SKU',
            '',
            '   ',
            None,
            'INVALID_99999_SKU'
        ]

        for sku in invalid_cases:
            with self.subTest(sku=sku):
                res = await handle_switch_product(sku)
                self.assertEqual(res['status'], 'error')
                self.assertIn(res.get('code'), (400, 404))

                # Verify ZERO mutation of state
                self.assertEqual(system.state.current_product_id, initial_active)
                self.assertEqual(system.state.product_name, initial_name)

    async def test_valid_transitions_a_b_a_and_idempotent_switches(self):
        # 1. Switch A -> B
        res_b = await handle_switch_product('SKU_SW_B')
        self.assertEqual(res_b['status'], 'success')
        self.assertEqual(res_b['code'], 200)
        self.assertEqual(system.state.current_product_id, 'SKU_SW_B')
        self.assertEqual(system.state.product_name, 'Sản Phẩm Switch B')

        # 2. Switch B -> A
        res_a = await handle_switch_product('SKU_SW_A')
        self.assertEqual(res_a['status'], 'success')
        self.assertEqual(res_a['code'], 200)
        self.assertEqual(system.state.current_product_id, 'SKU_SW_A')
        self.assertEqual(system.state.product_name, 'Sản Phẩm Switch A')

        # 3. Idempotent Switch A -> A
        res_a_again = await handle_switch_product('SKU_SW_A')
        self.assertEqual(res_a_again['status'], 'success')
        self.assertEqual(system.state.current_product_id, 'SKU_SW_A')

        # 4. Invalid then Valid Recovery
        res_bad = await handle_switch_product('BOGUS_SKU')
        self.assertEqual(res_bad['status'], 'error')
        self.assertEqual(system.state.current_product_id, 'SKU_SW_A')

        res_recover = await handle_switch_product('SKU_SW_B')
        self.assertEqual(res_recover['status'], 'success')
        self.assertEqual(system.state.current_product_id, 'SKU_SW_B')

    async def test_concurrent_switches_resolve_cleanly(self):
        results = await asyncio.gather(
            handle_switch_product('SKU_SW_A'),
            handle_switch_product('SKU_SW_B'),
            handle_switch_product('INVALID_CONCURRENT_SKU'),
            return_exceptions=True
        )
        self.assertEqual(results[2]['status'], 'error')
        self.assertIn(system.state.current_product_id, ('SKU_SW_A', 'SKU_SW_B'))