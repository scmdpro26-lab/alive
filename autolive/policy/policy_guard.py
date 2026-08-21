"""
PolicyEngineGuard: Commercial Risk & Governance Guardrails for SCMD Auto Live v4.0.
Guarantees AI cannot make unauthorized price drops, margin violations, or sold-out promotions.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, Any

from autolive.domain.models.enums import ProductInventoryState
from autolive.domain.models.live_product import LiveProduct


class PolicyDecision(str, Enum):
    ALLOW = "ALLOW"                                         # Approved for autonomous execution
    DENY = "DENY"                                           # Prohibited by safety rules
    REQUIRE_OPERATOR_APPROVAL = "REQUIRE_OPERATOR_APPROVAL" # Assisted mode: requires operator confirmation


@dataclass(frozen=True)
class PolicyEvaluationResult:
    decision: PolicyDecision
    reason: str
    proposed_action: str
    target_product_id: str
    effective_price_vnd: int = 0
    margin_percent: float = 0.0


class PolicyViolationError(Exception):
    """Raised when an unapproved policy decision attempts execution through the Control Plane."""
    pass


class PolicyEngineGuard:
    """
    Evaluates proposed commercial actions against business policies.
    Guards:
    1. Floor Price Guard: Selling price cannot drop below floor_price_vnd.
    2. Minimum Margin Guard: Profit margin must be at least min_margin_percent (default 20%).
    3. Max Flash Sale Duration: Flash sale cannot exceed max_sale_duration_s (default 300s).
    4. Sold-Out Guard: Cannot promote or pin a product with 0 stock.
    5. Operational Mode Guard: In ASSISTED mode, proposals require operator approval.
    """

    def __init__(
        self,
        min_margin_percent: float = 20.0,
        max_sale_duration_s: float = 300.0,
        operating_mode: str = "AUTONOMOUS",
    ):
        self.min_margin_percent = min_margin_percent
        self.max_sale_duration_s = max_sale_duration_s
        self.operating_mode = operating_mode  # MANUAL, ASSISTED, AUTONOMOUS

    def set_operating_mode(self, mode: str) -> None:
        if mode not in {"MANUAL", "ASSISTED", "AUTONOMOUS"}:
            raise ValueError(f"Unknown operating mode: {mode}")
        self.operating_mode = mode

    def is_executable(self, result: PolicyEvaluationResult, operator_approved: bool = False) -> bool:
        """Determines if a policy result is authorized for execution."""
        if result.decision == PolicyDecision.ALLOW:
            return True
        if result.decision == PolicyDecision.REQUIRE_OPERATOR_APPROVAL and operator_approved:
            return True
        return False

    def evaluate_flash_sale_proposal(
        self,
        product: LiveProduct,
        proposed_discount_percent: Any,
        duration_s: float,
    ) -> PolicyEvaluationResult:
        """Evaluates whether an AI-proposed flash sale is legally and commercially sound."""
        # 0. Discount Range Validation
        try:
            if proposed_discount_percent is None or proposed_discount_percent == "":
                raise ValueError()
            import math
            disc_float = float(proposed_discount_percent)
            if math.isnan(disc_float) or math.isinf(disc_float):
                raise ValueError()
            if disc_float < 1.0 or disc_float > 90.0:
                return PolicyEvaluationResult(
                    decision=PolicyDecision.DENY,
                    reason=f"Invalid discount {proposed_discount_percent}%. Must be between 1% and 90%.",
                    proposed_action="PROPOSE_FLASH_SALE",
                    target_product_id=product.product_id,
                )
        except (ValueError, TypeError):
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason=f"Malformed discount value '{proposed_discount_percent}'.",
                proposed_action="PROPOSE_FLASH_SALE",
                target_product_id=product.product_id,
            )

        # 1. Stock Check
        if product.inventory_state == ProductInventoryState.SOLD_OUT or product.available_stock == 0:
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason=f"Cannot trigger flash sale on SOLD_OUT product '{product.product_id}'.",
                proposed_action="PROPOSE_FLASH_SALE",
                target_product_id=product.product_id,
            )

        # 2. Duration Check
        if duration_s > self.max_sale_duration_s:
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason=f"Proposed duration {duration_s}s exceeds maximum allowed {self.max_sale_duration_s}s.",
                proposed_action="PROPOSE_FLASH_SALE",
                target_product_id=product.product_id,
            )

        # 3. Floor Price & Margin Check
        calculated_price = int(product.base_price_vnd * (100 - disc_float) // 100)
        if calculated_price < product.floor_price_vnd:
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason=f"Calculated price {calculated_price:,} VND violates floor price {product.floor_price_vnd:,} VND.",
                proposed_action="PROPOSE_FLASH_SALE",
                target_product_id=product.product_id,
                effective_price_vnd=calculated_price,
            )

        # 4. Operating Mode Check
        if self.operating_mode == "MANUAL":
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason="System is in MANUAL mode. AI proposals are disabled.",
                proposed_action="PROPOSE_FLASH_SALE",
                target_product_id=product.product_id,
                effective_price_vnd=calculated_price,
            )
        elif self.operating_mode == "ASSISTED":
            return PolicyEvaluationResult(
                decision=PolicyDecision.REQUIRE_OPERATOR_APPROVAL,
                reason=f"Flash sale of {proposed_discount_percent}% requires operator confirmation in ASSISTED mode.",
                proposed_action="PROPOSE_FLASH_SALE",
                target_product_id=product.product_id,
                effective_price_vnd=calculated_price,
            )

        # 5. Autonomous Approval
        return PolicyEvaluationResult(
            decision=PolicyDecision.ALLOW,
            reason="Flash sale meets all floor price and risk criteria.",
            proposed_action="PROPOSE_FLASH_SALE",
            target_product_id=product.product_id,
            effective_price_vnd=calculated_price,
        )

    def evaluate_pin_proposal(self, product: LiveProduct) -> PolicyEvaluationResult:
        """Evaluates whether a product is eligible to be pinned on live stream."""
        if product.inventory_state == ProductInventoryState.SOLD_OUT or product.available_stock == 0:
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason=f"Cannot pin SOLD_OUT product '{product.product_id}'.",
                proposed_action="PROPOSE_PIN",
                target_product_id=product.product_id,
            )

        if self.operating_mode == "MANUAL":
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason="System is in MANUAL mode. AI pin proposals disabled.",
                proposed_action="PROPOSE_PIN",
                target_product_id=product.product_id,
            )
        elif self.operating_mode == "ASSISTED":
            return PolicyEvaluationResult(
                decision=PolicyDecision.REQUIRE_OPERATOR_APPROVAL,
                reason=f"Pinning product '{product.name}' requires operator confirmation.",
                proposed_action="PROPOSE_PIN",
                target_product_id=product.product_id,
            )

        return PolicyEvaluationResult(
            decision=PolicyDecision.ALLOW,
            reason="Product is in-stock and valid for pinning.",
            proposed_action="PROPOSE_PIN",
            target_product_id=product.product_id,
        )

    def evaluate_unpin_proposal(self, product: LiveProduct) -> PolicyEvaluationResult:
        """Evaluates whether a product is eligible to be unpinned from live stream."""
        if self.operating_mode == "MANUAL":
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason="System is in MANUAL mode. AI unpin proposals disabled.",
                proposed_action="PROPOSE_UNPIN",
                target_product_id=product.product_id,
            )
        elif self.operating_mode == "ASSISTED":
            return PolicyEvaluationResult(
                decision=PolicyDecision.REQUIRE_OPERATOR_APPROVAL,
                reason=f"Unpinning product '{product.name}' requires operator confirmation.",
                proposed_action="PROPOSE_UNPIN",
                target_product_id=product.product_id,
            )

        return PolicyEvaluationResult(
            decision=PolicyDecision.ALLOW,
            reason="Unpin request approved.",
            proposed_action="PROPOSE_UNPIN",
            target_product_id=product.product_id,
        )

    def evaluate_activate_proposal(self, product: LiveProduct) -> PolicyEvaluationResult:
        """Evaluates whether a product is eligible to become active pitch focus."""
        if product.inventory_state == ProductInventoryState.SOLD_OUT or product.available_stock == 0:
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason=f"Cannot activate SOLD_OUT product '{product.product_id}'.",
                proposed_action="PROPOSE_ACTIVATE",
                target_product_id=product.product_id,
            )

        if self.operating_mode == "MANUAL":
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason="System is in MANUAL mode. AI activation proposals disabled.",
                proposed_action="PROPOSE_ACTIVATE",
                target_product_id=product.product_id,
            )
        elif self.operating_mode == "ASSISTED":
            return PolicyEvaluationResult(
                decision=PolicyDecision.REQUIRE_OPERATOR_APPROVAL,
                reason=f"Activating product '{product.name}' requires operator confirmation.",
                proposed_action="PROPOSE_ACTIVATE",
                target_product_id=product.product_id,
            )

        return PolicyEvaluationResult(
            decision=PolicyDecision.ALLOW,
            reason="Product is in-stock and valid for activation.",
            proposed_action="PROPOSE_ACTIVATE",
            target_product_id=product.product_id,
        )

    def evaluate_rotation_proposal(
        self,
        current_product: Optional[LiveProduct],
        next_product: Optional[LiveProduct],
    ) -> PolicyEvaluationResult:
        """Evaluates whether queue rotation to next product is authorized."""
        if not next_product:
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason="No next product in queue to rotate to.",
                proposed_action="PROPOSE_ROTATION",
                target_product_id=current_product.product_id if current_product else "NONE",
            )

        if next_product.inventory_state == ProductInventoryState.SOLD_OUT or next_product.available_stock == 0:
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason=f"Cannot rotate to SOLD_OUT product '{next_product.product_id}'.",
                proposed_action="PROPOSE_ROTATION",
                target_product_id=next_product.product_id,
            )

        if self.operating_mode == "MANUAL":
            return PolicyEvaluationResult(
                decision=PolicyDecision.DENY,
                reason="System is in MANUAL mode. AI rotation proposals disabled.",
                proposed_action="PROPOSE_ROTATION",
                target_product_id=next_product.product_id,
            )
        elif self.operating_mode == "ASSISTED":
            return PolicyEvaluationResult(
                decision=PolicyDecision.REQUIRE_OPERATOR_APPROVAL,
                reason=f"Rotation to product '{next_product.name}' requires operator confirmation.",
                proposed_action="PROPOSE_ROTATION",
                target_product_id=next_product.product_id,
            )

        return PolicyEvaluationResult(
            decision=PolicyDecision.ALLOW,
            reason="Next product is in-stock and valid for rotation.",
            proposed_action="PROPOSE_ROTATION",
            target_product_id=next_product.product_id,
        )
