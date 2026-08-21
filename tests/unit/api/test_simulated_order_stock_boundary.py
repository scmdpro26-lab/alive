import asyncio
import unittest
from autolive.domain.models.enums import ProductInventoryState
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.product_variant import ProductVariant
from autolive.api.routes import handle_simulate_order
from autolive.app.lifecycle import system

class TestSimulatedOrderStockBoundary(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        system.config.allow_simulations = True
        self.prod = LiveProduct(
            product_id='SKU_SIM_ORDER_PROD',
            name='Sản Phẩm Sim Order',
            category='Thời Trang',
            base_price_vnd=100000,
            floor_price_vnd=50000,
            variants=[
                ProductVariant('SKU_S0', 'S0', 'Zero', price_vnd=100000, stock=0),
                ProductVariant('SKU_S1', 'S1', 'One', price_vnd=100000, stock=1),
                ProductVariant('SKU_S2', 'S2', 'Two', price_vnd=100000, stock=2),
                ProductVariant('SKU_S10', 'S10', 'Ten', price_vnd=100000, stock=10),
            ],
        )

    async def asyncSetUp(self):
        system.config.allow_simulations = True
        if not system.queue_engine.queue.get_product('SKU_SIM_ORDER_PROD'):
            await system.queue_engine.enqueue_product(self.prod)
        else:
            await system.queue_engine.update_product_state(self.prod)

    async def test_full_stock_quantity_matrix_and_strict_rejections(self):
        # Stock variants: 0, 1, 2, 10
        # Quantities to test: -1, 0, 1, 2, 3, 10, 11
        matrix = [
            # (sku_id, initial_stock, requested_qty, expect_success)
            ('SKU_S0', 0, -1, False),
            ('SKU_S0', 0, 0, False),
            ('SKU_S0', 0, 1, False),
            ('SKU_S2', 2, 10, False), # Stock 2, Qty 10 -> REJECT (No partial fulfillment)
            ('SKU_S2', 2, 3, False),  # Stock 2, Qty 3 -> REJECT
            ('SKU_S2', 2, 2, True),   # Stock 2, Qty 2 -> ACCEPT
            ('SKU_S10', 10, 10, True),# Stock 10, Qty 10 -> ACCEPT
            ('SKU_S10', 0, 1, False), # Stock 0 (after exhausted) -> REJECT
        ]

        for sku, initial_stock, qty, expect_success in matrix:
            with self.subTest(sku=sku, qty=qty, expect_success=expect_success):
                res = await handle_simulate_order({
                    'product_id': 'SKU_SIM_ORDER_PROD',
                    'sku_id': sku,
                    'quantity': qty,
                    'buyer_name': 'Tester'
                })
                if expect_success:
                    self.assertEqual(res['status'], 'success')
                    self.assertEqual(res['code'], 200)
                else:
                    self.assertEqual(res['status'], 'error')
                    self.assertIn(res.get('code'), (400, 404, 409))

    async def test_invalid_product_and_nonexistent_sku_rejection(self):
        res_nonprod = await handle_simulate_order({'product_id': 'NON_EXISTENT_PROD', 'quantity': 1})
        self.assertEqual(res_nonprod['status'], 'error')
        self.assertEqual(res_nonprod['code'], 404)

        res_nonsku = await handle_simulate_order({'product_id': 'SKU_SIM_ORDER_PROD', 'sku_id': 'NON_SKU', 'quantity': 1})
        self.assertEqual(res_nonsku['status'], 'error')
        self.assertEqual(res_nonsku['code'], 404)

    async def test_revenue_and_orders_consistency_under_concurrent_orders(self):
        fresh_prod = LiveProduct(
            product_id='SKU_CONCUR_STOCK',
            name='Sản Phẩm Concurrency',
            category='Thời Trang',
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[ProductVariant('SKU_C5', 'C5', 'Five', price_vnd=200000, stock=5)],
        )
        if not system.queue_engine.queue.get_product('SKU_CONCUR_STOCK'):
            await system.queue_engine.enqueue_product(fresh_prod)
        else:
            await system.queue_engine.update_product_state(fresh_prod)

        # Send 10 concurrent orders of 1 unit each (only 5 should succeed)
        tasks = [
            handle_simulate_order({'product_id': 'SKU_CONCUR_STOCK', 'sku_id': 'SKU_C5', 'quantity': 1, 'buyer_name': f'Buyer_{i}'})
            for i in range(10)
        ]
        results = await asyncio.gather(*tasks)

        success_count = sum(1 for r in results if r.get('status') == 'success')
        error_count = sum(1 for r in results if r.get('status') == 'error')

        self.assertEqual(success_count, 5)
        self.assertEqual(error_count, 5)

        p_final = system.queue_engine.queue.get_product('SKU_CONCUR_STOCK')
        v_final = p_final.variants[0]
        self.assertEqual(v_final.stock, 0)
        self.assertEqual(p_final.inventory_state, ProductInventoryState.SOLD_OUT)
        # Revenue must match EXACTLY 5 * 200,000 = 1,000,000 (No phantom revenue!)
        self.assertEqual(p_final.metrics.revenue_vnd, 1000000)
        self.assertEqual(p_final.metrics.orders_paid, 5)