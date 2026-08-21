"""
Product Engine: Manages product catalog, stock, and promotions.
Sole writer to ProductSlice in ShowState (Invariant A2).
"""

from typing import Dict, List, Optional
import logging

from autolive.domain.products.product import Product, SKUVariant, StockInfo, Promotion
from autolive.domain.state.show_state import ShowState

logger = logging.getLogger(__name__)


class ProductEngine:
    """
    Manages commercial data, inventory, and promotions.
    Provides context to Live Brain and Layer 1 OBS display.
    """

    def __init__(self):
        self._products: Dict[str, Product] = {}
        self._active_product_id: Optional[str] = None

    def add_product(self, product: Product) -> None:
        self._products[product.product_id] = product
        if self._active_product_id is None:
            self._active_product_id = product.product_id

    def get_product(self, product_id: str) -> Optional[Product]:
        return self._products.get(product_id)

    def update_product(
        self,
        product_id: str,
        name: Optional[str] = None,
        base_price: Optional[float] = None,
        discount_percent: Optional[float] = None,
    ) -> Optional[Product]:
        product = self._products.get(product_id)
        if not product:
            return None
        new_name = name if name is not None else product.name
        new_price = base_price if base_price is not None else product.base_price
        
        promo = None
        if discount_percent is not None and discount_percent > 0:
            promo = Promotion(
                promotion_id=f"promo_{product_id}",
                discount_percent=float(discount_percent),
                name=f"Giảm {int(discount_percent)}%",
                start_time=0.0,
                end_time=9999999999.0,
            )
        
        updated = Product(
            product_id=product.product_id,
            name=new_name,
            base_price=new_price,
            variants=product.variants,
            promotions=[promo] if promo else product.promotions,
            cta_text=product.cta_text,
            selling_points=product.selling_points,
            faqs=product.faqs,
            description=product.description,
        )
        self._products[product_id] = updated
        return updated

    def get_active_product(self) -> Optional[Product]:
        if self._active_product_id:
            return self._products.get(self._active_product_id)
        return None

    def set_active_product(self, product_id: str, state: ShowState) -> ShowState:
        """Switch active product and update ShowState's ProductSlice."""
        product = self._products.get(product_id)
        if not product:
            raise ValueError(f"Product '{product_id}' not found in catalog")

        self._active_product_id = product_id
        promo = product.active_promotion
        discount_pct = promo.discount_percent if promo else 0.0
        promo_id = promo.promotion_id if promo else None

        updated_state = state.with_product_update(
            product_id=product.product_id,
            name=product.name,
            price=product.base_price,
            stock=product.total_stock,
            promotion_id=promo_id,
            discount_percent=discount_pct,
        )
        logger.info(f"ProductEngine switched active product to {product.name} ({product_id})")
        return updated_state

    def decrement_stock(self, product_id: str, quantity: int, state: ShowState) -> ShowState:
        """Decrement inventory on order and sync ProductSlice."""
        product = self._products.get(product_id)
        if not product:
            return state

        # Create updated variant list with reduced stock
        updated_variants = []
        remaining_to_deduct = quantity
        for v in product.variants:
            if remaining_to_deduct > 0 and v.stock > 0:
                deduct = min(v.stock, remaining_to_deduct)
                new_stock = v.stock - deduct
                remaining_to_deduct -= deduct
                updated_variants.append(
                    SKUVariant(
                        sku_id=v.sku_id,
                        size=v.size,
                        color=v.color,
                        stock=new_stock,
                        price=v.price,
                        discount_price=v.discount_price,
                    )
                )
            else:
                updated_variants.append(v)

        updated_product = Product(
            product_id=product.product_id,
            name=product.name,
            base_price=product.base_price,
            cta_text=product.cta_text,
            variants=updated_variants,
            promotions=product.promotions,
            selling_points=product.selling_points,
            faqs=product.faqs,
            description=product.description,
        )
        self._products[product_id] = updated_product

        if self._active_product_id == product_id:
            promo = updated_product.active_promotion
            return state.with_product_update(
                product_id=updated_product.product_id,
                name=updated_product.name,
                price=updated_product.base_price,
                stock=updated_product.total_stock,
                promotion_id=promo.promotion_id if promo else None,
                discount_percent=promo.discount_percent if promo else 0.0,
            )
        return state
