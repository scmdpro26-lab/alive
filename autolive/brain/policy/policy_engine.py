"""
Policy and Safety Engine: Validates planned responses against platform rules and commercial truth.
Prevents AI hallucinations, fake stock/pricing, and policy violations (Invariant 34).
"""

from typing import Tuple
import logging

from autolive.domain.actions.action_request import ActionRequest
from autolive.brain.context.context_engine import LiveContext

logger = logging.getLogger(__name__)

# Banned / High-Risk TikTok words in live commerce
BANNED_KEYWORDS = [
    "trị dứt điểm",
    "chữa khỏi 100%",
    "số 1 thế giới",
    "tốt nhất việt nam",
    "cam kết khỏi",
    "hàng cấm",
    "thuốc kích dục",
]


class PolicyEngine:
    """
    Evaluates ActionRequests before submission to LiveDirector.
    """

    def validate_action(self, action: ActionRequest, context: LiveContext) -> Tuple[bool, str]:
        """
        Returns (is_valid, reason).
        """
        payload = action.payload
        text = payload.get("text", "").lower()

        # 1. Banned Keywords Filter
        for banned in BANNED_KEYWORDS:
            if banned in text:
                return False, f"Policy violation: contains forbidden claim keyword '{banned}'"

        # 2. Commercial Truth Check (Stock & Pricing consistency - Invariant 34)
        if action.action_type in ("TTS_PRICE_ANSWER", "TTS_STOCK_ANSWER"):
            # Strictly enforce ProductPrecondition guard against stale/hallucinated product pricing
            if context.current_product_id:
                has_product_guard = any(
                    hasattr(c, "expected_product_id") and c.expected_product_id == context.current_product_id
                    for c in action.preconditions
                )
                if not has_product_guard:
                    logger.warning(
                        f"Action {action.action_id} rejected by PolicyEngine: missing ProductPrecondition guard for '{context.current_product_id}'"
                    )
                    return False, f"Anti-hallucination violation: {action.action_type} missing required ProductPrecondition guard for product '{context.current_product_id}' (Invariant 34)"

        return True, "Passed all safety and policy checks"
