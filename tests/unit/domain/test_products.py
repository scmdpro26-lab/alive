"""
Unit tests for Product, SKUVariant, StockInfo, Promotion, and Commercial domain models.
"""

import time
import unittest
from autolive.domain.products.product import (
    Product,
    SKUVariant,
    StockInfo,
    Promotion,
    SellingPoint,
    FAQItem,
)


class TestDomainProducts(unittest.TestCase):

    def test_product_variants_and_stock(self):
        v1 = SKUVariant(
            sku_id="SKU_L_BLACK",
            size="L",
            color="Black",
            stock=12,
            price=299000.0,
            discount_price=249000.0,
        )
        v2 = SKUVariant(
            sku_id="SKU_M_BLACK",
            size="M",
            color="Black",
            stock=0,
            price=299000.0,
        )

        self.assertTrue(v1.is_in_stock)
        self.assertEqual(v1.effective_price, 249000.0)
        self.assertFalse(v2.is_in_stock)
        self.assertEqual(v2.effective_price, 299000.0)

        product = Product(
            product_id="PROD_POLO_01",
            name="Áo Polo Nam Cao Cấp",
            base_price=299000.0,
            variants=[v1, v2],
        )
        self.assertEqual(product.total_stock, 12)
        found = product.get_variant_by_size_color("L", "Black")
        self.assertIsNotNone(found)
        self.assertEqual(found.sku_id, "SKU_L_BLACK")

    def test_promotion_validity(self):
        now = time.time()
        active_promo = Promotion(
            promotion_id="PROMO_FLASH_35",
            name="Flash Sale 35%",
            discount_percent=35.0,
            start_time=now - 100,
            end_time=now + 1000,
            is_active=True,
        )
        self.assertTrue(active_promo.is_valid_now())

        expired_promo = Promotion(
            promotion_id="PROMO_OLD",
            name="Old Promo",
            discount_percent=10.0,
            start_time=now - 2000,
            end_time=now - 1000,
            is_active=True,
        )
        self.assertFalse(expired_promo.is_valid_now())


if __name__ == "__main__":
    unittest.main()
