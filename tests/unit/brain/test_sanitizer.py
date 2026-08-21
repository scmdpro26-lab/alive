"""
Unit tests for UserNameSanitizer and IntentEngine sanitization gateway.
Verifies defense against TTS injection, profanity, spam, and emoji corruption.
"""

import pytest
from autolive.brain.intent.sanitizer import UserNameSanitizer
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.intent.intent_types import IntentType
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.domain.state.show_state import ShowState
from autolive.brain.context.context_engine import LiveContext
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.products.product import Product, SKUVariant


class TestUserNameSanitizer:
    """Test suite for UserNameSanitizer moderation rules."""

    def test_valid_vietnamese_names(self):
        assert UserNameSanitizer.sanitize("Nguyễn Văn A") == "Nguyễn Văn A"
        assert UserNameSanitizer.sanitize("Trần Hà") == "Trần Hà"
        assert UserNameSanitizer.sanitize("Bé Miu 99") == "Bé Miu 99"
        assert UserNameSanitizer.sanitize("Thanh_Thảo") == "Thanh_Thảo"
        assert UserNameSanitizer.sanitize("John Doe") == "John Doe"

    def test_strips_emojis_and_special_symbols(self):
        assert UserNameSanitizer.sanitize("Lan Anh ❤️🔥🥰") == "Lan Anh"
        assert UserNameSanitizer.sanitize("🎉🎉🎉") is None
        assert UserNameSanitizer.sanitize("A 👻") is None  # remaining len < 2
        assert UserNameSanitizer.sanitize("Tony 🌟 Đẹp Trai") == "Tony Đẹp Trai"

    def test_filters_profanity_and_slurs(self):
        # Accented profanity
        assert UserNameSanitizer.sanitize("địt mẹ shop") is None
        assert UserNameSanitizer.sanitize("con đĩ chó") is None
        assert UserNameSanitizer.sanitize("thằng lồn") is None
        assert UserNameSanitizer.sanitize("cặc to") is None
        assert UserNameSanitizer.sanitize("đụ má") is None

        # Unaccented profanity & leetspeak
        assert UserNameSanitizer.sanitize("dm shop") is None
        assert UserNameSanitizer.sanitize("d.m may") is None
        assert UserNameSanitizer.sanitize("vcl shop") is None
        assert UserNameSanitizer.sanitize("dcm") is None
        assert UserNameSanitizer.sanitize("dume") is None
        assert UserNameSanitizer.sanitize("suc vat") is None

    def test_filters_gambling_and_scam_keywords(self):
        assert UserNameSanitizer.sanitize("nhà cái uy tín") is None
        assert UserNameSanitizer.sanitize("kubet tài xỉu") is None
        assert UserNameSanitizer.sanitize("sunwin go88") is None
        assert UserNameSanitizer.sanitize("casino trực tuyến") is None
        assert UserNameSanitizer.sanitize("lừa đảo") is None

    def test_filters_spam_links_and_phone_numbers(self):
        assert UserNameSanitizer.sanitize("Zalo 0901234567") is None
        assert UserNameSanitizer.sanitize("ShopABC.com") is None
        assert UserNameSanitizer.sanitize("https://t.me/scam") is None
        assert UserNameSanitizer.sanitize("0988776655") is None
        assert UserNameSanitizer.sanitize("fb.com/quangcao") is None

    def test_length_constraints(self):
        assert UserNameSanitizer.sanitize("") is None
        assert UserNameSanitizer.sanitize("   ") is None
        assert UserNameSanitizer.sanitize("A") is None  # < 2 chars
        assert UserNameSanitizer.sanitize(None) is None

        # Too long string is capped to <= 20 chars
        long_name = "Nguyễn Hoàng Minh Đức Tuấn Anh"
        sanitized = UserNameSanitizer.sanitize(long_name)
        assert sanitized is not None
        assert len(sanitized) <= 20
        assert sanitized == "Nguyễn Hoàng Minh Đứ"


class TestIntentAndPlannerSanitizationPipeline:
    """Test full pipeline integration from IntentEngine to ResponsePlanner."""

    @pytest.fixture
    def intent_engine(self):
        return IntentEngine()

    @pytest.fixture
    def response_planner(self):
        return ResponsePlanner()

    @pytest.fixture
    def sample_product(self):
        return Product(
            product_id="prod_01",
            name="Áo Thun Polo",
            base_price=199000,
            variants=[
                SKUVariant(sku_id="sku_01", size="L", color="Đen", stock=50, price=199000),
            ],
            description="Cotton 100%",
        )

    @pytest.fixture
    def sample_context(self, sample_product):
        show_state = ShowState().with_product_update(
            product_id=sample_product.product_id,
            name=sample_product.name,
            price=sample_product.base_price,
            stock=sample_product.total_stock,
        )
        return LiveContext(show_state=show_state, active_product=sample_product)

    def test_order_intent_sanitization_clean_name(self, intent_engine, response_planner, sample_context):
        event = NormalizedEvent.create(
            event_type=EventType.ORDER,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "Minh Thư ✨", "product_name": "Áo Thun Polo"},
        )
        intent = intent_engine.classify_event(event)
        assert intent.entities["user_name"] == "Minh Thư"

        actions = response_planner.plan_actions(intent, sample_context)
        tts_action = next(a for a in actions if a.action_type == "ORDER_CELEBRATION_TTS")
        assert "Chúc mừng Minh Thư đã chốt đơn" in tts_action.payload["text"]

    def test_order_intent_sanitization_toxic_name_fallback(self, intent_engine, response_planner, sample_context):
        event = NormalizedEvent.create(
            event_type=EventType.ORDER,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "địt mẹ shop troll", "product_name": "Áo Thun Polo"},
        )
        intent = intent_engine.classify_event(event)
        assert intent.entities["user_name"] is None

        actions = response_planner.plan_actions(intent, sample_context)
        tts_action = next(a for a in actions if a.action_type == "ORDER_CELEBRATION_TTS")
        # Should fallback to "quý khách" and NEVER interpolate "None" or profanity
        assert "Chúc mừng quý khách đã chốt đơn" in tts_action.payload["text"]
        assert "địt mẹ" not in tts_action.payload["text"]
        assert "None" not in tts_action.payload["text"]

    def test_gift_intent_sanitization_toxic_name_fallback(self, intent_engine, response_planner, sample_context):
        event = NormalizedEvent.create(
            event_type=EventType.GIFT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "zalo 0909123456", "diamond_count": 100, "gift_name": "Sư tử"},
        )
        intent = intent_engine.classify_event(event)
        assert intent.entities["user_name"] is None

        actions = response_planner.plan_actions(intent, sample_context)
        tts_action = next(a for a in actions if a.action_type == "MAJOR_GIFT_TTS")
        assert "Cảm ơn bạn đã gửi tặng Sư tử" in tts_action.payload["text"]
        assert "0909" not in tts_action.payload["text"]
        assert "None" not in tts_action.payload["text"]

    def test_advisory_comment_toxic_name_fallback(self, intent_engine, response_planner, sample_context):
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "kubet_tai_xiu", "text": "em cao 1m70 nặng 65kg mặc size gì"},
        )
        intent = intent_engine.classify_event(event)
        assert intent.entities["user_name"] is None

        actions = response_planner.plan_actions(intent, sample_context)
        tts_action = next(a for a in actions if a.action_type == "TTS_ADVISORY_ANSWER")
        assert "Dạ chào quý khách" in tts_action.payload["text"]
        assert "kubet" not in tts_action.payload["text"]
        assert "None" not in tts_action.payload["text"]
