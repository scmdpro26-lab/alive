"""
Unit tests for SCMD Auto Live v4.0 Domain Models, Value Objects & Invariants.
"""

import unittest
from autolive.domain.models import (
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
    OrderState,
    HighlightCapability,
    MetricSource,
    ProductVariant,
    ProductContent,
    ProductScript,
    ObjectionHandling,
    ProductMetrics,
    LiveProduct,
    LiveProductQueue,
)


class TestDomainModelsSprint1(unittest.TestCase):

    def setUp(self):
        self.variant_1 = ProductVariant(
            sku_id="SKU_POLO_BLACK_L",
            sku_code="POLO-BLK-L",
            variant_name="Áo Polo Đen Size L",
            price_vnd=299000,
            discount_price_vnd=194000,
            stock=10,
            size="L",
            color="Đen",
        )
        self.variant_2 = ProductVariant(
            sku_id="SKU_POLO_WHITE_M",
            sku_code="POLO-WHT-M",
            variant_name="Áo Polo Trắng Size M",
            price_vnd=299000,
            discount_price_vnd=194000,
            stock=5,
            size="M",
            color="Trắng",
        )
        self.content = ProductContent(
            hook_video_url="/assets/videos/video1.mp4",
            broll_video_url="/assets/videos/1.mp4",
            tryon_video_url="/assets/videos/2.mp4",
            cta_video_url="/assets/videos/3.mp4",
            thumbnail_url="/assets/images/polo.jpg",
        )
        self.script = ProductScript(
            hook_script="Chào mừng quý khách đến với deal sốc!",
            feature_script="Vải cá sấu 100% cotton co giãn 4 chiều.",
            tryon_script="Người mẫu 1m75 mặc size L cực đẹp.",
            fomo_cta_script="Chỉ còn vài chiếc, bấm giỏ hàng ngay!",
            key_selling_points=["Chống nhăn", "Thấm hút mồ hôi", "Bền màu"],
            objection_handlings=[
                ObjectionHandling("giá", "PRICE_TOO_HIGH", "Dạ đây là giá trực tiếp tại xưởng không qua trung gian ạ!"),
                ObjectionHandling("size", "SIZE_QUESTION", "Bên em có đủ size từ 50kg đến 85kg các bác nhé!"),
            ],
        )
        self.product = LiveProduct(
            product_id="PROD_POLO_01",
            name="Áo Polo Nam Thể Thao",
            category="Thời Trang Nam",
            base_price_vnd=299000,
            floor_price_vnd=150000,
            variants=[self.variant_1, self.variant_2],
            content=self.content,
            script=self.script,
        )

    def test_integer_currency_invariants(self):
        """Monetary values must be integer VND and cannot be negative."""
        self.assertEqual(self.variant_1.price_vnd, 299000)
        self.assertEqual(self.variant_1.effective_price_vnd, 194000)
        # Backward compatibility properties
        self.assertEqual(self.variant_1.price, 299000.0)
        self.assertEqual(self.variant_1.effective_price, 194000.0)

        with self.assertRaises(ValueError):
            ProductVariant("SKU_ERR", "ERR", "Err", price_vnd=-100)

    def test_floor_price_invariant(self):
        """Floor price cannot exceed base price."""
        with self.assertRaises(ValueError):
            LiveProduct(
                product_id="P_INVALID",
                name="Invalid",
                category="Test",
                base_price_vnd=100000,
                floor_price_vnd=120000,  # Floor > Base
            )

    def test_selling_price_calculation_with_flash_sale(self):
        """Selling price calculation must respect floor price in flash sales."""
        # 50% discount on 299,000 is 149,500, but floor is 150,000
        discounted_product = self.product.with_commerce_state(ProductCommerceState.FLASH_SALE, discount_percent=50)
        self.assertEqual(discounted_product.current_selling_price_vnd, 150000)

        # 30% discount on 299,000 is 209,300 (above floor)
        discounted_product_2 = self.product.with_commerce_state(ProductCommerceState.FLASH_SALE, discount_percent=30)
        self.assertEqual(discounted_product_2.current_selling_price_vnd, 209300)

    def test_stock_decrement_and_inventory_state_transition(self):
        """Decrementing stock transitions to LOW_STOCK and SOLD_OUT automatically."""
        self.assertEqual(self.product.total_stock, 15)
        self.assertEqual(self.product.inventory_state, ProductInventoryState.IN_STOCK)

        # Decrement 10 units of variant 1 -> total becomes 5 -> LOW_STOCK
        p_low = self.product.with_stock_decrement("SKU_POLO_BLACK_L", 10)
        self.assertEqual(p_low.total_stock, 5)
        self.assertEqual(p_low.inventory_state, ProductInventoryState.LOW_STOCK)

        # Decrement remaining 5 units of variant 2 -> total becomes 0 -> SOLD_OUT
        p_soldout = p_low.with_stock_decrement("SKU_POLO_WHITE_M", 5)
        self.assertEqual(p_soldout.total_stock, 0)
        self.assertEqual(p_soldout.inventory_state, ProductInventoryState.SOLD_OUT)
        self.assertFalse(p_soldout.is_in_stock)

    def test_objection_handling_matching(self):
        """Script matches buyer objections correctly."""
        res_price = self.script.find_objection_response("Sao giá đắt thế shop?")
        self.assertIn("giá trực tiếp tại xưởng", res_price)

        res_size = self.script.find_objection_response("Tư vấn size giúp mình")
        self.assertIn("50kg đến 85kg", res_size)

        res_none = self.script.find_objection_response("Giao hàng nhanh không?")
        self.assertIsNone(res_none)

    def test_product_metrics_derived_funnel(self):
        """Metrics distinguish derived clicks/cart opens and update paid revenue."""
        m = ProductMetrics()
        m = m.with_impression(100)
        m = m.with_derived_click(20)
        m = m.with_derived_cart_open(10)
        m = m.with_order_created()
        m = m.with_order_paid(194000)

        self.assertEqual(m.impressions, 100)
        self.assertEqual(m.derived_clicks, 20)
        self.assertEqual(m.derived_cart_opens, 10)
        self.assertEqual(m.derived_ctr, 20.0)
        self.assertEqual(m.conversion_rate, 1.0)
        self.assertEqual(m.revenue_vnd, 194000)
        self.assertEqual(m.metric_source, MetricSource.DERIVED)

    def test_live_product_queue_invariants(self):
        """Queue enforces single active pin invariant and safe rotation."""
        p1 = self.product
        p2 = LiveProduct(
            product_id="PROD_JEAN_02",
            name="Quần Jean Co Giãn",
            category="Thời Trang Nam",
            base_price_vnd=399000,
            floor_price_vnd=250000,
            variants=[ProductVariant("SKU_J_30", "J-30", "Jean 30", price_vnd=399000, stock=8)],
        )

        q = LiveProductQueue()
        q = q.enqueue(p1)
        q = q.enqueue(p2)

        self.assertEqual(q.total_products, 2)
        self.assertEqual(q.active_product_id, "PROD_POLO_01")
        self.assertIsNone(q.pinned_product_id)

        # Pin product 1
        q = q.pin_product("PROD_POLO_01")
        self.assertEqual(q.pinned_product_id, "PROD_POLO_01")
        self.assertTrue(q.get_product("PROD_POLO_01").is_pinned)

        # Pin product 2 -> Product 1 is automatically UNPINNED (Single Active Pin Invariant)
        q = q.pin_product("PROD_JEAN_02")
        self.assertEqual(q.pinned_product_id, "PROD_JEAN_02")
        self.assertTrue(q.get_product("PROD_JEAN_02").is_pinned)
        self.assertFalse(q.get_product("PROD_POLO_01").is_pinned)

        # Unpin product 2
        q = q.unpin_product("PROD_JEAN_02")
        self.assertIsNone(q.pinned_product_id)
        self.assertFalse(q.get_product("PROD_JEAN_02").is_pinned)


if __name__ == "__main__":
    unittest.main()
