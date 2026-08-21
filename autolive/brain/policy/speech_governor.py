"""
MC Speech Governor & Comment Burst Aggregator.
Regulates MC speech pacing, enforces natural cooldowns for BGM / video audio,
and aggregates high-frequency comment bursts into single representative co-host responses.
"""

from typing import Dict, List, Optional, Tuple, Any
import time
import logging
from collections import defaultdict

from autolive.brain.intent.intent_types import IntentType

logger = logging.getLogger(__name__)


class MCSpeechGovernor:
    """
    Governor for MC speech timing and pacing.
    Enforces:
      1. min_interval_s: Minimum gap between background timeline speeches.
      2. cooldown_after_speech_s: Silence period after speech to give room to BGM/Video.
      3. max_consecutive_responses: Limits consecutive replies before requiring a burst cooldown.
      4. max_speech_duration_s: Upper limit on single speech length.
    """

    def __init__(
        self,
        min_interval_s: float = 6.0,
        max_speech_duration_s: float = 12.0,
        cooldown_after_speech_s: float = 4.0,
        max_consecutive_responses: int = 2,
        burst_cooldown_s: float = 8.0,
    ):
        self.min_interval_s = min_interval_s
        self.max_speech_duration_s = max_speech_duration_s
        self.cooldown_after_speech_s = cooldown_after_speech_s
        self.max_consecutive_responses = max_consecutive_responses
        self.burst_cooldown_s = burst_cooldown_s

        self._last_speech_started_at: float = 0.0
        self._last_speech_finished_at: float = 0.0
        self._consecutive_responses: int = 0

    @property
    def consecutive_responses(self) -> int:
        return self._consecutive_responses

    def can_mc_speak(self, intent_type: str, now: Optional[float] = None) -> Tuple[bool, str]:
        """
        Evaluates whether MC is allowed to speak for a given intent.
        Returns (is_allowed, reason).
        """
        t = now if now is not None else time.time()

        # 1. High-priority commercial & safety events always bypass cooldowns
        high_priority_intents = {
            IntentType.ORDER_CELEBRATION.value,
            IntentType.MAJOR_GIFT_REACTION.value,
            IntentType.PRODUCT_PIN_SYNC.value,
            IntentType.EMERGENCY_STOP.value,
            "ORDER_CELEBRATION",
            "MAJOR_GIFT_REACTION",
            "PRODUCT_PIN_SYNC",
            "EMERGENCY_STOP",
            "CRITICAL_ORDER",
        }
        if intent_type in high_priority_intents:
            return True, f"High-priority commercial/safety event '{intent_type}' permitted immediately"

        # 2. Check if currently in burst cooldown (after hitting max_consecutive_responses)
        if self._consecutive_responses >= self.max_consecutive_responses:
            elapsed_since_finished = t - self._last_speech_finished_at
            if elapsed_since_finished < self.burst_cooldown_s:
                remaining = round(self.burst_cooldown_s - elapsed_since_finished, 2)
                return (
                    False,
                    f"MC in burst cooldown ({remaining}s remaining) after {self._consecutive_responses} consecutive responses",
                )
            else:
                # Burst cooldown period expired -> reset counter
                self._consecutive_responses = 0

        # 3. Interactive Q&A (Viewer comments, Price, Stock, Advisory)
        interactive_intents = {
            IntentType.PRICE_QUERY.value,
            IntentType.STOCK_QUERY.value,
            IntentType.SIZE_QUERY.value,
            IntentType.COLOR_QUERY.value,
            IntentType.PRODUCT_QUERY.value,
            IntentType.PURCHASE_INTENT.value,
            IntentType.ADVISORY_QUERY.value,
            IntentType.GIFT_REACTION.value,
            IntentType.FOLLOW_RESPONSE.value,
            IntentType.SHARE_RESPONSE.value,
            "PRICE_QUERY",
            "STOCK_QUERY",
            "SIZE_QUERY",
            "COLOR_QUERY",
            "PRODUCT_QUERY",
            "PURCHASE_INTENT",
            "ADVISORY_QUERY",
            "GIFT_REACTION",
            "FOLLOW_RESPONSE",
            "SHARE_RESPONSE",
        }
        if intent_type in interactive_intents:
            return True, f"Interactive Q&A '{intent_type}' permitted"

        # 4. Background Timeline Scripts & Narration (TIMELINE_NARRATION, ROOM_ACTIVATION, etc.)
        elapsed_since_finished = t - self._last_speech_finished_at
        if elapsed_since_finished < self.cooldown_after_speech_s:
            remaining = round(self.cooldown_after_speech_s - elapsed_since_finished, 2)
            return False, f"In post-speech cooldown ({remaining}s remaining) for BGM/Video headroom"

        elapsed_since_started = t - self._last_speech_started_at
        if elapsed_since_started < self.min_interval_s:
            remaining = round(self.min_interval_s - elapsed_since_started, 2)
            return False, f"Minimum interval between background timeline speech ({remaining}s remaining)"

        return True, "Background narration permitted"

    def record_speech_started(self, text: str = "", duration_s: float = 3.0, now: Optional[float] = None) -> None:
        """Records the beginning of speech and increments consecutive response counter."""
        t = now if now is not None else time.time()
        self._last_speech_started_at = t
        self._consecutive_responses += 1
        dur = min(duration_s, self.max_speech_duration_s)
        self._last_speech_finished_at = t + dur
        logger.debug(f"[SpeechGovernor] Speech started: len={len(text)}, dur={dur}s, count={self._consecutive_responses}")

    def record_speech_finished(self, now: Optional[float] = None, duration_s: Optional[float] = None) -> None:
        """Explicitly marks speech as finished and arms the cooldown."""
        t = now if now is not None else time.time()
        self._last_speech_finished_at = t
        logger.debug(f"[SpeechGovernor] Speech finished at t={t}")

    def reset(self) -> None:
        """Resets governor state."""
        self._last_speech_started_at = 0.0
        self._last_speech_finished_at = 0.0
        self._consecutive_responses = 0


class CommentBurstAggregator:
    """
    Collects incoming comments over a sliding window (e.g. 2.0s),
    clusters similar questions (Size, Price, Material, Stock, Shipping, Greetings),
    and produces 1 aggregated representative response instead of spamming TTS.
    """

    def __init__(self, burst_window_s: float = 2.0):
        self.burst_window_s = burst_window_s
        self._buffer: List[Dict[str, Any]] = []

    def add_comment(self, user_name: str, message: str, now: Optional[float] = None) -> None:
        """Buffers an incoming viewer comment."""
        t = now if now is not None else time.time()
        self._buffer.append({
            "user_name": user_name or "Khách hàng",
            "message": message or "",
            "timestamp": t,
        })

    def flush_pending(self, now: Optional[float] = None) -> List[Dict[str, Any]]:
        """
        Aggregates and deduplicates all buffered comments.
        Returns list of structured aggregated response dictionaries.
        """
        t = now if now is not None else time.time()
        if not self._buffer:
            return []

        pending = list(self._buffer)
        self._buffer.clear()

        # Group comments by semantic topic
        grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for item in pending:
            topic = self._classify_comment_topic(item["message"])
            grouped[topic].append(item)

        aggregated_results: List[Dict[str, Any]] = []
        for topic, comments in grouped.items():
            count = len(comments)
            users = [c["user_name"] for c in comments]
            primary_msg = comments[0]["message"]

            if count > 1:
                # Deduplicate and synthesize a collective co-host response
                agg_text = self._synthesize_burst_response(topic, comments)
                aggregated_results.append({
                    "topic": topic,
                    "count": count,
                    "users": users,
                    "representative_message": primary_msg,
                    "aggregated_text": agg_text,
                    "is_burst": True,
                })
            else:
                aggregated_results.append({
                    "topic": topic,
                    "count": 1,
                    "users": users,
                    "representative_message": primary_msg,
                    "aggregated_text": primary_msg,
                    "is_burst": False,
                })

        return aggregated_results

    def _classify_comment_topic(self, message: str) -> str:
        import re
        msg = message.lower()

        # Size queries
        if any(k in msg for k in ["size", "cỡ", "kg", "m5", "m6", "m7", "m8", "nặng", "cao", "vừa không", "form"]):
            # Check if specific size like "size L", "size XL", "cỡ M" or isolated size letter
            size_match = re.search(r'(?:size|cỡ)\s*(xxl|xl|xs|[smlp])\b|\b(xxl|xl|xs|[smlp])\b', msg)
            if size_match:
                matched_sz = (size_match.group(1) or size_match.group(2)).upper()
                if matched_sz in ("XXL", "XL", "XS", "S", "M", "L"):
                    return f"SIZE_{matched_sz}"
            return "SIZE"

        # Price / Discount queries
        if any(k in msg for k in ["giá", "bao nhiêu", "nhiêu", "tiền", "sale", "giảm", "deal", "rẻ"]):
            return "PRICE"

        # Stock / Availability queries
        if any(k in msg for k in ["còn không", "còn hàng", "hết chưa", "có sẵn", "sẵn"]):
            return "STOCK"

        # Material / Quality queries
        if any(k in msg for k in ["chất", "vải", "cotton", "xịn", "co giãn", "mát", "dày", "chính hãng"]):
            return "MATERIAL"

        # Shipping / Delivery queries
        if any(k in msg for k in ["ship", "giao", "khi nào nhận", "hỏa tốc", "vận chuyển"]):
            return "SHIPPING"

        # Greeting queries
        if any(k in msg for k in ["chào", "hello", "hi ", "shop ơi"]):
            return "GREETING"

        return "GENERAL"

    def _synthesize_burst_response(self, topic: str, comments: List[Dict[str, Any]]) -> str:
        if topic.startswith("SIZE_"):
            size_name = topic.replace("SIZE_", "")
            return f"Dạ nhiều anh chị đang hỏi size {size_name}, bên em vẫn còn sẵn hàng ạ!"
        elif topic == "SIZE":
            return "Dạ nhiều anh chị đang hỏi size, bên em có đầy đủ size số từ M đến XL cho các bác lựa chọn ạ!"
        elif topic == "PRICE":
            return "Dạ nhiều anh chị đang hỏi giá, sản phẩm đang có giá cực ưu đãi trong livestream hôm nay ạ!"
        elif topic == "STOCK":
            return "Dạ nhiều anh chị đang hỏi, sản phẩm này hiện vẫn còn sẵn hàng trong giỏ, mọi người nhanh tay chốt nhé!"
        elif topic == "MATERIAL":
            return "Dạ nhiều bạn đang quan tâm chất liệu, mẫu này bằng vải cotton cao cấp co giãn 4 chiều cực thoáng mát nha!"
        elif topic == "SHIPPING":
            return "Dạ các đơn đặt trên livestream shop sẽ đóng gói và gửi ngay trong hôm nay ạ!"
        elif topic == "GREETING":
            return "Dạ shop chào tất cả các anh chị vừa mới vào xem livestream nhé!"
        else:
            return "Dạ shop đã nhận được rất nhiều câu hỏi của các anh chị và đang giải đáp lần lượt đây ạ!"
