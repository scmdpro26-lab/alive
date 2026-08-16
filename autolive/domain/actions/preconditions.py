"""
Precondition implementations for Action validation against ShowState.
"""

from dataclasses import dataclass
from typing import Any, List

from autolive.domain.contracts.precondition import PreconditionProtocol


@dataclass(frozen=True)
class ProductPrecondition(PreconditionProtocol):
    """
    Guarantees action only executes if current_product matches expected SKU.
    """
    expected_product_id: str
    name: str = "ProductPrecondition"

    def evaluate(self, state: Any) -> bool:
        if not hasattr(state, "current_product_id"):
            return False
        return state.current_product_id == self.expected_product_id

    def get_failure_reason(self, state: Any) -> str:
        current = getattr(state, "current_product_id", None)
        return f"Product mismatch: expected '{self.expected_product_id}', but current is '{current}'"


@dataclass(frozen=True)
class StockPrecondition(PreconditionProtocol):
    """
    Guarantees action only executes if current stock is >= required min_stock.
    """
    min_stock: int
    name: str = "StockPrecondition"

    def evaluate(self, state: Any) -> bool:
        if not hasattr(state, "stock"):
            return False
        return state.stock >= self.min_stock

    def get_failure_reason(self, state: Any) -> str:
        current = getattr(state, "stock", None)
        return f"Stock insufficient: required >= {self.min_stock}, but current is {current}"


@dataclass(frozen=True)
class LiveStatusPrecondition(PreconditionProtocol):
    """
    Guarantees action only executes if show is RUNNING.
    """
    expected_status: str = "RUNNING"
    name: str = "LiveStatusPrecondition"

    def evaluate(self, state: Any) -> bool:
        if not hasattr(state, "live_status"):
            return False
        status = state.live_status
        status_val = status.value if hasattr(status, "value") else str(status)
        return status_val == self.expected_status

    def get_failure_reason(self, state: Any) -> str:
        current = getattr(state, "live_status", None)
        return f"LiveStatus mismatch: expected '{self.expected_status}', but current is '{current}'"


@dataclass(frozen=True)
class CompositePrecondition(PreconditionProtocol):
    """
    Combines multiple preconditions with AND semantics.
    """
    conditions: List[PreconditionProtocol]
    name: str = "CompositePrecondition"

    def evaluate(self, state: Any) -> bool:
        return all(cond.evaluate(state) for cond in self.conditions)

    def get_failure_reason(self, state: Any) -> str:
        failed = [
            f"[{c.name}: {c.get_failure_reason(state)}]"
            for c in self.conditions
            if not c.evaluate(state)
        ]
        return " AND ".join(failed)
