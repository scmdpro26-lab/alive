"""
Commerce Executor: Executes arbitrated commercial operations (Pin, Unpin, Activate, Rotate, Flash Sale)
on the ProductQueueEngine via the unified ExecutionGateway under mandatory PolicyEngineGuard validation.
"""

import logging
from typing import Optional, TYPE_CHECKING

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.base_executor import BaseExecutor
from autolive.policy.policy_guard import PolicyEngineGuard, PolicyViolationError

if TYPE_CHECKING:
    from autolive.engines.queue_engine import ProductQueueEngine

logger = logging.getLogger(__name__)


class CommerceExecutor(BaseExecutor):
    """
    Concrete Commerce Executor driving commercial state mutations
    through ProductQueueEngine under LiveDirector and PolicyEngineGuard supervision.
    Enforces that unapproved policy decisions cannot mutate state under any circumstance.
    """

    def __init__(
        self,
        queue_engine: "ProductQueueEngine",
        policy_guard: Optional[PolicyEngineGuard] = None,
    ):
        super().__init__(ActionDomain.COMMERCE)
        self.queue_engine: "ProductQueueEngine" = queue_engine
        self.policy_guard: PolicyEngineGuard = policy_guard or PolicyEngineGuard()

    async def execute(self, action: ActionRequest) -> bool:
        self._current_action = action
        payload = action.payload or {}
        action_type = action.action_type
        operator_approved = bool(payload.get("operator_approved", False))

        try:
            if action_type == "PIN_PRODUCT":
                product_id = payload.get("product_id")
                if not product_id:
                    raise ValueError("Missing product_id for PIN_PRODUCT")
                prod = self.queue_engine.queue.get_product(product_id)
                if not prod:
                    raise KeyError(f"Product '{product_id}' not found in queue.")

                # Enforce Policy Guard boundary
                eval_res = self.policy_guard.evaluate_pin_proposal(prod)
                if not self.policy_guard.is_executable(eval_res, operator_approved):
                    raise PolicyViolationError(
                        f"PIN_PRODUCT rejected by Policy Guard: {eval_res.reason} (decision={eval_res.decision.value})"
                    )

                await self.queue_engine.pin_product(product_id)

            elif action_type == "UNPIN_PRODUCT":
                product_id = payload.get("product_id") or self.queue_engine.queue.pinned_product_id
                if not product_id:
                    raise ValueError("No active product to UNPIN")
                prod = self.queue_engine.queue.get_product(product_id)
                if prod:
                    eval_res = self.policy_guard.evaluate_unpin_proposal(prod)
                    if not self.policy_guard.is_executable(eval_res, operator_approved):
                        raise PolicyViolationError(
                            f"UNPIN_PRODUCT rejected by Policy Guard: {eval_res.reason} (decision={eval_res.decision.value})"
                        )
                await self.queue_engine.unpin_product(product_id)

            elif action_type == "ACTIVATE_PRODUCT":
                product_id = payload.get("product_id")
                if not product_id:
                    raise ValueError("Missing product_id for ACTIVATE_PRODUCT")
                prod = self.queue_engine.queue.get_product(product_id)
                if not prod:
                    raise KeyError(f"Product '{product_id}' not found in queue.")

                eval_res = self.policy_guard.evaluate_activate_proposal(prod)
                if not self.policy_guard.is_executable(eval_res, operator_approved):
                    raise PolicyViolationError(
                        f"ACTIVATE_PRODUCT rejected by Policy Guard: {eval_res.reason} (decision={eval_res.decision.value})"
                    )

                await self.queue_engine.activate_product(product_id)

            elif action_type == "ROTATE_PRODUCT":
                curr_prod = self.queue_engine.queue.get_active_product()
                next_prod = self.queue_engine.queue.next_queued_product()
                eval_res = self.policy_guard.evaluate_rotation_proposal(curr_prod, next_prod)
                if not self.policy_guard.is_executable(eval_res, operator_approved):
                    raise PolicyViolationError(
                        f"ROTATE_PRODUCT rejected by Policy Guard: {eval_res.reason} (decision={eval_res.decision.value})"
                    )

                await self.queue_engine.rotate_to_next_product()

            elif action_type == "APPLY_FLASH_SALE":
                product_id = payload.get("product_id") or self.queue_engine.queue.active_product_id
                if not product_id:
                    raise ValueError("Missing product_id for APPLY_FLASH_SALE")
                discount_percent = int(payload.get("discount_percent", 30))
                duration_s = float(payload.get("duration_s", 180.0))

                prod = self.queue_engine.queue.get_product(product_id)
                if not prod:
                    raise KeyError(f"Product '{product_id}' not found in queue.")

                eval_res = self.policy_guard.evaluate_flash_sale_proposal(prod, discount_percent, duration_s)
                if not self.policy_guard.is_executable(eval_res, operator_approved):
                    raise PolicyViolationError(
                        f"APPLY_FLASH_SALE rejected by Policy Guard: {eval_res.reason} (decision={eval_res.decision.value})"
                    )

                await self.queue_engine.apply_flash_sale(product_id, discount_percent)

            else:
                logger.warning(f"CommerceExecutor encountered unknown action_type '{action_type}'")

            self.notify_complete(action.action_id)
            return True

        except Exception as e:
            logger.error(f"CommerceExecutor failed on action {action.action_id} ({action_type}): {e}")
            if action.lifecycle_state in (ActionLifecycleState.EXECUTING, ActionLifecycleState.RESUMED):
                action.transition_to(ActionLifecycleState.FAILED)
            return False

    async def interrupt(self, action_id: str) -> bool:
        self._current_action = None
        return True

    async def cancel(self, action_id: str) -> bool:
        self._current_action = None
        return True
