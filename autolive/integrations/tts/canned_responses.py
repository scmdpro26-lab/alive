"""
Pre-recorded and Canned Responses for circuit breaker fallback (GS-09, GS-16).
"""

from typing import Dict, Optional


CANNED_RESPONSES: Dict[str, str] = {
    "GREETING_DEFAULT": "Dạ em chào toàn thể quý anh chị đang theo dõi phiên livestream ạ!",
    "ORDER_THANK_DEFAULT": "Cảm ơn quý khách đã chốt đơn thành công! Shop sẽ đóng gói và gửi đi sớm nhất ạ.",
    "CART_REMINDER": "Các bác bấm ngay vào góc trái màn hình để xem giỏ hàng và nhận mã giảm giá nhé!",
    "FOLLOW_THANK": "Em cảm ơn anh chị đã bấm follow kênh của shop ạ!",
    "SHARE_THANK": "Cảm ơn các bác đã chia sẻ livestream ủng hộ shop nhiệt tình nha!",
    "STOCK_LOW_ALERT": "Số lượng khuyến mãi có hạn, các bác nhanh tay bấm đặt hàng kẻo hết size nhé!",
}


def get_canned_fallback(intent_key: str, default: Optional[str] = None) -> str:
    """Return pre-defined deterministic fallback response for an intent."""
    return CANNED_RESPONSES.get(intent_key, default or CANNED_RESPONSES["CART_REMINDER"])
