"""
Product and Commercial Domain Models.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import time


@dataclass(frozen=True)
class SKUVariant:
    sku_id: str
    size: str
    color: str
    stock: int
    price: float
    discount_price: Optional[float] = None
    barcode: Optional[str] = None

    @property
    def effective_price(self) -> float:
        return self.discount_price if self.discount_price is not None else self.price

    @property
    def is_in_stock(self) -> bool:
        return self.stock > 0


@dataclass(frozen=True)
class StockInfo:
    sku_id: str
    total_stock: int
    reserved_stock: int = 0

    @property
    def available_stock(self) -> int:
        return max(0, self.total_stock - self.reserved_stock)


@dataclass(frozen=True)
class Promotion:
    promotion_id: str
    name: str
    discount_percent: float = 0.0
    discount_amount: float = 0.0
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    is_active: bool = True

    def is_valid_now(self) -> bool:
        now = time.time()
        if not self.is_active:
            return False
        if self.start_time and now < self.start_time:
            return False
        if self.end_time and now > self.end_time:
            return False
        return True


@dataclass(frozen=True)
class SellingPoint:
    title: str
    description: str
    order: int = 0


@dataclass(frozen=True)
class FAQItem:
    question: str
    answer: str
    keywords: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class Product:
    product_id: str
    name: str
    base_price: float
    cta_text: str = "Bấm vào giỏ hàng ngay để nhận ưu đãi!"
    variants: List[SKUVariant] = field(default_factory=list)
    promotions: List[Promotion] = field(default_factory=list)
    selling_points: List[SellingPoint] = field(default_factory=list)
    faqs: List[FAQItem] = field(default_factory=list)
    description: str = ""

    @property
    def total_stock(self) -> int:
        return sum(v.stock for v in self.variants)

    @property
    def active_promotion(self) -> Optional[Promotion]:
        for p in self.promotions:
            if p.is_valid_now():
                return p
        return None

    def get_variant_by_size_color(self, size: str, color: Optional[str] = None) -> Optional[SKUVariant]:
        for v in self.variants:
            if v.size.upper() == size.upper():
                if color is None or v.color.upper() == color.upper():
                    return v
        return None
