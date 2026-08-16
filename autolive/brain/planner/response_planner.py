"""
Response Planner: Plans concrete ActionRequests from ClassifiedIntents and LiveContext.
Coordinates multi-actuator actions (Audio + MC + OBS).
"""

from typing import List, Optional
import logging

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.preconditions import ProductPrecondition
from autolive.brain.intent.intent_types import IntentType, ClassifiedIntent
from autolive.brain.context.context_engine import LiveContext

logger = logging.getLogger(__name__)


class ResponsePlanner:
    """
    Translates semantic intent + real-time context into a synchronized bundle of ActionRequests.
    """

    def plan_actions(self, intent: ClassifiedIntent, context: LiveContext) -> List[ActionRequest]:
        actions: List[ActionRequest] = []
        product = context.active_product
        current_prod_id = context.current_product_id

        # 1. ORDER CELEBRATION (Priority 1)
        if intent.intent_type == IntentType.ORDER_CELEBRATION:
            user_name = intent.entities.get("user_name", "quý khách")
            prod_name = intent.entities.get("product_name", product.name if product else "sản phẩm")
            text = f"Tuyệt vời! Chúc mừng {user_name} đã chốt đơn thành công {prod_name} ạ!"

            # Action 1: Order SFX / Audio Announcement
            actions.append(
                ActionRequest.create(
                    action_type="ORDER_CELEBRATION_TTS",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.CRITICAL_ORDER,
                    payload={"text": text, "duration_s": 0.03},
                    trace_context=intent.trace_context,
                )
            )
            # Action 2: MC Celebrate Gesture
            actions.append(
                ActionRequest.create(
                    action_type="CELEBRATE",
                    domain=ActionDomain.MC,
                    priority=AudioPriority.CRITICAL_ORDER,
                    payload={"expression": "HAPPY", "duration_s": 0.03},
                    trace_context=intent.trace_context,
                )
            )

        # 2. MAJOR GIFT REACTION (Priority 2)
        elif intent.intent_type == IntentType.MAJOR_GIFT_REACTION:
            user_name = intent.entities.get("user_name", "bạn")
            gift_name = intent.entities.get("gift_name", "món quà")
            text = f"Cảm ơn {user_name} đã gửi tặng {gift_name} cực kỳ giá trị ủng hộ shop nha!"

            actions.append(
                ActionRequest.create(
                    action_type="MAJOR_GIFT_TTS",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.MAJOR_GIFT,
                    payload={"text": text, "duration_s": 0.03},
                    trace_context=intent.trace_context,
                )
            )
            actions.append(
                ActionRequest.create(
                    action_type="CELEBRATE",
                    domain=ActionDomain.MC,
                    priority=AudioPriority.MAJOR_GIFT,
                    payload={"expression": "SURPRISED", "duration_s": 0.03},
                    trace_context=intent.trace_context,
                )
            )

        # 3. PRICE QUERY (Priority 3)
        elif intent.intent_type == IntentType.PRICE_QUERY:
            if not product:
                return []

            price_str = f"{int(context.price):,}đ".replace(",", ".")
            discount_pct = int(context.show_state.discount_percent)
            if discount_pct > 0:
                text = f"Dạ sản phẩm {product.name} đang được giảm giá {discount_pct}%, chỉ còn {price_str} anh chị nhé!"
            else:
                text = f"Dạ sản phẩm {product.name} hiện có giá niêm yết là {price_str} ạ!"

            # Guard with ProductPrecondition to prevent outdated price speech (GS-04, GS-12)
            preconditions = []
            if current_prod_id:
                preconditions.append(ProductPrecondition(expected_product_id=current_prod_id))

            actions.append(
                ActionRequest.create(
                    action_type="TTS_PRICE_ANSWER",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.TTS_INTERACTIVE,
                    payload={"text": text, "duration_s": 0.03},
                    preconditions=preconditions,
                    trace_context=intent.trace_context,
                )
            )

        # 4. STOCK & SIZE QUERY (Priority 3)
        elif intent.intent_type == IntentType.STOCK_QUERY:
            if not product:
                return []

            requested_size = intent.entities.get("size")
            if requested_size:
                variant = product.get_variant_by_size_color(requested_size)
                if variant and variant.is_in_stock:
                    text = f"Dạ size {requested_size} bên em vẫn còn hàng anh chị nhé, bấm vào giỏ hàng đặt ngay nha!"
                else:
                    text = f"Dạ size {requested_size} hiện đang tạm hết, anh chị tham khảo các size khác giúp em nhé!"
            else:
                if context.stock > 0:
                    text = f"Dạ sản phẩm hiện còn sẵn hàng đầy đủ size số, các bác nhanh tay bấm đặt hàng nha!"
                else:
                    text = "Dạ sản phẩm này vừa tạm hết hàng, shop đang cập nhật thêm lô mới ạ!"

            preconditions = []
            if current_prod_id:
                preconditions.append(ProductPrecondition(expected_product_id=current_prod_id))

            actions.append(
                ActionRequest.create(
                    action_type="TTS_STOCK_ANSWER",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.TTS_INTERACTIVE,
                    payload={"text": text, "duration_s": 0.03},
                    preconditions=preconditions,
                    trace_context=intent.trace_context,
                )
            )

        # 5. PURCHASE INTENT (Priority 3)
        elif intent.intent_type == IntentType.PURCHASE_INTENT:
            user_name = intent.entities.get("user_name", "anh chị")
            text = f"Dạ {user_name} bấm vào biểu tượng giỏ hàng ở góc dưới bên trái màn hình để chọn màu và size nha!"
            actions.append(
                ActionRequest.create(
                    action_type="TTS_CART_GUIDE",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.TTS_INTERACTIVE,
                    payload={"text": text, "duration_s": 0.03},
                    trace_context=intent.trace_context,
                )
            )

        # 6. SOCIAL & GIFT RESPONSES (Priority 5)
        elif intent.intent_type in (IntentType.GIFT_REACTION, IntentType.FOLLOW_RESPONSE, IntentType.SHARE_RESPONSE):
            user_name = intent.entities.get("user_name", "bạn")
            text = f"Cảm ơn {user_name} đã ủng hộ livestream của shop nha!"
            actions.append(
                ActionRequest.create(
                    action_type="SOCIAL_CHIME",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.SOCIAL_CHIME,
                    payload={"text": text, "duration_s": 0.02},
                    ttl_seconds=5.0,
                    trace_context=intent.trace_context,
                )
            )

        # 7. LOW VALUE / EMOJI -> NO ACTION (Invariant 15)
        elif intent.intent_type in (IntentType.LOW_VALUE_SOCIAL, IntentType.IGNORE):
            return []

        return actions
