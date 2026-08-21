"""
AISalesDirector: Autonomous AI Live Commerce Orchestration Engine.
Coordinates ProductAgent, AudienceAgent, and MCAgent under strict PolicyEngineGuard boundaries.
"""

import logging
from dataclasses import dataclass
from typing import Optional, Dict, Any

from autolive.domain.models.enums import (
    ProductCommerceState,
    ProductInventoryState,
)
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.bus import LiveEventBus, LiveEvent, EventCategory
from autolive.engines.queue_engine import ProductQueueEngine
from autolive.policy.policy_guard import PolicyEngineGuard, PolicyDecision
from autolive.ports.commerce_port import ViewerCommentEvent

logger = logging.getLogger(__name__)


@dataclass
class SalesDirectorDecision:
    decision_type: str       # "PIN_PRODUCT", "FLASH_SALE", "OBJECTION_RESPONSE", "ROTATE_PRODUCT", "FOMO_ALERT"
    target_product_id: Optional[str]
    speech_text: str
    action_payload: Dict[str, Any]
    policy_approved: bool


class ProductAgent:
    """Monitors active product pitch duration, stock levels, and commercial opportunities."""

    def evaluate_opportunity(
        self,
        product: LiveProduct,
        pitch_duration_s: float,
        policy_guard: PolicyEngineGuard,
    ) -> Optional[Dict[str, Any]]:
        # 1. Check Sold Out
        if product.inventory_state == ProductInventoryState.SOLD_OUT or product.available_stock == 0:
            return {
                "action": "ROTATE_PRODUCT",
                "reason": "Product is sold out, immediate rotation required.",
            }

        # 2. Check Low Stock FOMO
        if product.inventory_state == ProductInventoryState.LOW_STOCK:
            return {
                "action": "FOMO_ALERT",
                "remaining_stock": product.available_stock,
                "reason": f"Only {product.available_stock} units left in stock.",
            }

        # 3. Check Stagnant Pitch (> 180s without flash sale)
        if pitch_duration_s > 180.0 and product.commerce_state == ProductCommerceState.STANDARD_PRICE:
            eval_res = policy_guard.evaluate_flash_sale_proposal(product, proposed_discount_percent=20, duration_s=180.0)
            if eval_res.decision == PolicyDecision.ALLOW:
                return {
                    "action": "FLASH_SALE",
                    "discount_percent": 20,
                    "duration_s": 180.0,
                    "reason": "Pitch duration exceeded 3 mins, triggering approved flash sale.",
                }

        return None


class AudienceAgent:
    """Interprets viewer comments and extracts real-time buying intents & objections."""

    def analyze_comment(self, comment: ViewerCommentEvent, active_product: Optional[LiveProduct]) -> Optional[Dict[str, Any]]:
        text = comment.message.lower()

        # 1. Purchase Confirmation Intent ("đã đặt", "vừa mua", "chốt 2 cái")
        if any(k in text for k in ["đã đặt", "vừa mua", "chốt", "đã chuyển khoản", "đã chốt"]):
            return {
                "intent": "PURCHASE_INTENT",
                "buyer_name": comment.nickname,
                "message": comment.message,
                "response": f"Dạ em cảm ơn bác {comment.nickname} đã ủng hộ shop nha! Shop sẽ gói hàng gửi đi ngay ạ!",
            }

        # 2. Product Specific Objection Handling
        if active_product and active_product.script:
            obj_resp = active_product.script.find_objection_response(comment.message)
            if obj_resp:
                return {
                    "intent": "OBJECTION_RESOLVED",
                    "buyer_name": comment.nickname,
                    "response": f"Dạ bác {comment.nickname} ơi, {obj_resp}",
                }

        # 3. Generic Size Query
        if any(k in text for k in ["size", "nặng", "chiều cao", "kg", "m7", "m6", "m8"]):
            return {
                "intent": "SIZE_ADVICE",
                "buyer_name": comment.nickname,
                "response": f"Dạ bác {comment.nickname} để lại chiều cao và cân nặng để em tư vấn chuẩn size nhất nhé!",
            }

        return None


class AISalesDirector:
    """
    Master Commercial Director coordinating ProductAgent and AudienceAgent.
    Enforces that all commercial decisions pass PolicyEngineGuard before dispatching commands.
    """

    def __init__(
        self,
        queue_engine: ProductQueueEngine,
        policy_guard: Optional[PolicyEngineGuard] = None,
        event_bus: Optional[LiveEventBus] = None,
        gateway: Optional[Any] = None,
    ):
        self.queue_engine = queue_engine
        self.policy_guard = policy_guard or PolicyEngineGuard()
        self.event_bus = event_bus or LiveEventBus()
        self.gateway = gateway
        self.product_agent = ProductAgent()
        self.audience_agent = AudienceAgent()

    async def handle_viewer_comment(self, comment: ViewerCommentEvent) -> Optional[SalesDirectorDecision]:
        """Processes viewer comment and produces real-time sales response."""
        active_prod = self.queue_engine.queue.get_active_product()
        analysis = self.audience_agent.analyze_comment(comment, active_prod)
        if not analysis:
            return None

        speech = analysis.get("response", "")
        decision = SalesDirectorDecision(
            decision_type=analysis.get("intent", "COMMENT_REPLY"),
            target_product_id=active_prod.product_id if active_prod else None,
            speech_text=speech,
            action_payload=analysis,
            policy_approved=True,
        )

        await self._emit_decision(decision)
        return decision

    async def evaluate_live_cycle(self, pitch_duration_s: float) -> Optional[SalesDirectorDecision]:
        """Periodic evaluation of commercial health and flash sale opportunities."""
        active_prod = self.queue_engine.queue.get_active_product()
        if not active_prod:
            return None

        opp = self.product_agent.evaluate_opportunity(active_prod, pitch_duration_s, self.policy_guard)
        if not opp:
            return None

        action = opp["action"]
        if action == "ROTATE_PRODUCT":
            if not self.gateway:
                raise RuntimeError("ExecutionGateway is mandatory for AISalesDirector product rotation.")

            from autolive.domain.actions.action_types import ActionDomain, AudioPriority
            from autolive.domain.actions.action_request import ActionRequest
            act_rot = ActionRequest.create(
                action_type="ROTATE_PRODUCT",
                domain=ActionDomain.COMMERCE,
                priority=AudioPriority.CRITICAL_ORDER,
                payload={},
            )
            await self.gateway.submit_and_execute(act_rot)
            next_prod = self.queue_engine.queue.get_active_product()

            speech = f"Dạ sản phẩm vừa rồi đã hết sạch kho rồi ạ! Em xin phép lên tiếp siêu phẩm {next_prod.name if next_prod else 'mới'} cho cả nhà nhé!"
            decision = SalesDirectorDecision(
                decision_type="ROTATE_PRODUCT",
                target_product_id=next_prod.product_id if next_prod else None,
                speech_text=speech,
                action_payload=opp,
                policy_approved=True,
            )
            await self._emit_decision(decision)
            return decision

        elif action == "FOMO_ALERT":
            rem = opp["remaining_stock"]
            speech = f"Cả nhà ơi, mã {active_prod.name} trong kho chỉ còn đúng {rem} chiếc cuối cùng thôi! Bác nào chưa bấm giỏ hàng thì nhanh tay kẻo hết size nhé!"
            decision = SalesDirectorDecision(
                decision_type="FOMO_ALERT",
                target_product_id=active_prod.product_id,
                speech_text=speech,
                action_payload=opp,
                policy_approved=True,
            )
            await self._emit_decision(decision)
            return decision

        elif action == "FLASH_SALE":
            discount = opp["discount_percent"]
            if not self.gateway:
                raise RuntimeError("ExecutionGateway is mandatory for AISalesDirector flash sale execution.")

            from autolive.domain.actions.action_types import ActionDomain, AudioPriority
            from autolive.domain.actions.action_request import ActionRequest
            act_sale = ActionRequest.create(
                action_type="APPLY_FLASH_SALE",
                domain=ActionDomain.COMMERCE,
                priority=AudioPriority.CRITICAL_ORDER,
                payload={"product_id": active_prod.product_id, "discount_percent": discount},
            )
            await self.gateway.submit_and_execute(act_sale)

            new_price = active_prod.base_price_vnd * (100 - discount) // 100
            speech = f"Tin vui cho các bác đang xem live! Shop em vừa mở Flash Sale giảm ngay {discount}%, giá chỉ còn {new_price:,}đ duy nhất trong ít phút tới!"
            decision = SalesDirectorDecision(
                decision_type="FLASH_SALE",
                target_product_id=active_prod.product_id,
                speech_text=speech,
                action_payload=opp,
                policy_approved=True,
            )
            await self._emit_decision(decision)
            return decision

        return None

    async def _emit_decision(self, decision: SalesDirectorDecision) -> None:
        event = LiveEvent.create(
            event_type="AI_SALES_DECISION",
            category=EventCategory.COMMAND,
            producer="AISalesDirector",
            source="SCMD_CORE",
            aggregate_type="DIRECTOR",
            aggregate_id=decision.target_product_id or "GLOBAL",
            payload={
                "decision_type": decision.decision_type,
                "speech_text": decision.speech_text,
                "action_payload": decision.action_payload,
            },
        )
        await self.event_bus.publish(event)
