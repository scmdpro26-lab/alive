"""
Product Variant & SKU Domain Entities with Integer Currency (VND).
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ProductVariant:
    """
    Individual SKU Variant with exact integer monetary representation (VND).
    Prevents floating-point rounding errors in commercial discounting.
    """
    sku_id: str
    sku_code: str
    variant_name: str
    price_vnd: int
    discount_price_vnd: Optional[int] = None
    stock: int = 0
    reserved_stock: int = 0
    size: str = ""
    color: str = ""
    barcode: Optional[str] = None

    def __post_init__(self):
        if self.price_vnd < 0:
            raise ValueError(f"price_vnd cannot be negative: {self.price_vnd}")
        if self.discount_price_vnd is not None and self.discount_price_vnd < 0:
            raise ValueError(f"discount_price_vnd cannot be negative: {self.discount_price_vnd}")
        if self.stock < 0:
            raise ValueError(f"stock cannot be negative: {self.stock}")
        if self.reserved_stock < 0:
            raise ValueError(f"reserved_stock cannot be negative: {self.reserved_stock}")

    @property
    def effective_price_vnd(self) -> int:
        """Effective current selling price in VND."""
        return self.discount_price_vnd if self.discount_price_vnd is not None else self.price_vnd

    @property
    def effective_price(self) -> float:
        """Backward-compatible float accessor."""
        return float(self.effective_price_vnd)

    @property
    def price(self) -> float:
        """Backward-compatible float accessor."""
        return float(self.price_vnd)

    @property
    def discount_price(self) -> Optional[float]:
        """Backward-compatible float accessor."""
        return float(self.discount_price_vnd) if self.discount_price_vnd is not None else None

    @property
    def available_stock(self) -> int:
        """Stock available for sale excluding currently reserved units."""
        return max(0, self.stock - self.reserved_stock)

    @property
    def is_in_stock(self) -> bool:
        return self.available_stock > 0
