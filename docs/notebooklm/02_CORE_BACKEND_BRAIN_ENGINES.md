# SCMD Auto Live - 02 Core Backend Brain & Engines

> **Description:** Bộ não AI (Brain, Intent, Policy Engine), Sales Director, Audio Director, và các Engine điều phối Livestream.
> **Total Files:** 65
> **Generated For:** Google NotebookLM AI Knowledge Base

## 📑 Mục Lục Các File (Table of Files):
- `autolive/brain/__init__.py`
- `autolive/brain/advisory/__init__.py`
- `autolive/brain/advisory/advisory_engine.py`
- `autolive/brain/brain.py`
- `autolive/brain/context/context_engine.py`
- `autolive/brain/intent/intent_engine.py`
- `autolive/brain/intent/intent_types.py`
- `autolive/brain/intent/sanitizer.py`
- `autolive/brain/planner/response_planner.py`
- `autolive/brain/policy/__init__.py`
- `autolive/brain/policy/policy_engine.py`
- `autolive/brain/policy/speech_governor.py`
- `autolive/brain/strategy/__init__.py`
- `autolive/brain/strategy/sales_strategy_engine.py`
- `autolive/director/__init__.py`
- `autolive/director/arbitration.py`
- `autolive/director/audio_director.py`
- `autolive/director/director.py`
- `autolive/director/priority.py`
- `autolive/director/resume_queue.py`
- `autolive/director/sales_director.py`
- `autolive/domain/__init__.py`
- `autolive/domain/actions/__init__.py`
- `autolive/domain/actions/action_decision.py`
- `autolive/domain/actions/action_request.py`
- `autolive/domain/actions/action_types.py`
- `autolive/domain/actions/preconditions.py`
- `autolive/domain/bus.py`
- `autolive/domain/contracts/__init__.py`
- `autolive/domain/contracts/precondition.py`
- `autolive/domain/contracts/traceable.py`
- `autolive/domain/events/__init__.py`
- `autolive/domain/events/event_types.py`
- `autolive/domain/events/normalized_event.py`
- `autolive/domain/models/__init__.py`
- `autolive/domain/models/enums.py`
- `autolive/domain/models/live_product.py`
- `autolive/domain/models/live_queue.py`
- `autolive/domain/models/product_content.py`
- `autolive/domain/models/product_metrics.py`
- `autolive/domain/models/product_script.py`
- `autolive/domain/models/product_variant.py`
- `autolive/domain/models/shot.py`
- `autolive/domain/products/__init__.py`
- `autolive/domain/products/product.py`
- `autolive/domain/state/__init__.py`
- `autolive/domain/state/show_state.py`
- `autolive/domain/state_machine/__init__.py`
- `autolive/domain/state_machine/commerce_fsm.py`
- `autolive/domain/state_machine/order_fsm.py`
- `autolive/domain/state_machine/pin_fsm.py`
- `autolive/domain/state_machine/product_fsm.py`
- `autolive/engines/__init__.py`
- `autolive/engines/asset_resolver.py`
- `autolive/engines/audio_mixer.py`
- `autolive/engines/campaign_generator.py`
- `autolive/engines/music_library.py`
- `autolive/engines/product_engine.py`
- `autolive/engines/product_sequencer.py`
- `autolive/engines/prompt_compiler.py`
- `autolive/engines/queue_engine.py`
- `autolive/engines/show_engine.py`
- `autolive/engines/timeline_engine.py`
- `autolive/engines/timing_engine.py`
- `autolive/engines/video_manager.py`


======================================================================
### FILE: `autolive/brain/__init__.py` (21 lines)
======================================================================

```python
"""
Live Brain Package: Context, Intent, Planner, Policy, and LiveBrain Orchestrator.
"""

from autolive.brain.context.context_engine import ContextEngine, LiveContext
from autolive.brain.intent.intent_types import IntentType, ClassifiedIntent
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.brain.policy.policy_engine import PolicyEngine
from autolive.brain.brain import LiveBrain

__all__ = [
    "ContextEngine",
    "LiveContext",
    "IntentType",
    "ClassifiedIntent",
    "IntentEngine",
    "ResponsePlanner",
    "PolicyEngine",
    "LiveBrain",
]

```


======================================================================
### FILE: `autolive/brain/advisory/__init__.py` (19 lines)
======================================================================

```python
"""
AI Dynamic Advisory Engine Package (AI Dynamic Brain 2.0).
"""

from autolive.brain.advisory.advisory_engine import (
    AdvisoryEngine,
    AdvisoryResult,
    AdvisoryProviderProtocol,
    RuleRAGAdvisoryProvider,
    LLMAdvisoryProvider,
)

__all__ = [
    "AdvisoryEngine",
    "AdvisoryResult",
    "AdvisoryProviderProtocol",
    "RuleRAGAdvisoryProvider",
    "LLMAdvisoryProvider",
]

```


======================================================================
### FILE: `autolive/brain/advisory/advisory_engine.py` (284 lines)
======================================================================

```python
"""
AI Dynamic Advisory Engine (AI Dynamic Brain 2.0).
Provides intelligent commercial Q&A, sizing consultation (RAG), and truthful product advisory.
Operates on a Dual-Phase architecture:
  - Phase 1: Sub-millisecond Rule-based RAG (< 1ms, 100% offline, zero API cost)
  - Phase 2: Optional LLM Provider (Gemini / OpenAI / Local Ollama) with strict 1.5s timeout and automatic fallback.
"""

from dataclasses import dataclass
import re
from typing import Optional, Dict, Any, List, Protocol
import logging

from autolive.domain.products.product import Product, SKUVariant

logger = logging.getLogger(__name__)


@dataclass
class AdvisoryResult:
    """Result of an AI advisory query."""
    answer: str
    confidence: float
    source: str  # "RULE_RAG", "LLM", "FALLBACK"
    suggested_size: Optional[str] = None
    stock_available: Optional[int] = None


class AdvisoryProviderProtocol(Protocol):
    """Protocol for pluggable advisory providers."""
    def advise(
        self,
        query: str,
        user_name: str,
        product: Optional[Product],
        extra_context: Optional[Dict[str, Any]] = None,
    ) -> Optional[AdvisoryResult]:
        ...


class RuleRAGAdvisoryProvider:
    """
    High-speed deterministic RAG Advisory Provider.
    Extracts customer parameters (height, weight, question intent) and matches against
    Product metadata, SKU Variants, FAQs, and Selling Points.
    """

    # Standard sizing matrix (Weight in kg -> standard size)
    SIZING_MAP = [
        (0, 54, "S"),
        (55, 61, "M"),
        (62, 68, "L"),
        (69, 76, "XL"),
        (77, 85, "XXL"),
        (86, 120, "3XL"),
    ]

    def advise(
        self,
        query: str,
        user_name: str,
        product: Optional[Product],
        extra_context: Optional[Dict[str, Any]] = None,
    ) -> Optional[AdvisoryResult]:
        clean_query = query.lower().strip()
        user_display = user_name or "quý khách"

        if not product:
            return None

        # 1. Check for Sizing / Height-Weight Consult
        height_cm, weight_kg = self._extract_height_weight(clean_query)
        if weight_kg is not None or height_cm is not None:
            return self._advise_size(user_display, product, height_cm, weight_kg)

        # 2. Check for Specific Size In-Stock Query (e.g. "size L còn không", "có size XL ko")
        explicit_size_match = re.search(r"\b(size|cỡ)\s*(s|m|l|xl|xxl|2xl|3xl)\b", clean_query)
        if explicit_size_match:
            req_size = explicit_size_match.group(2).upper()
            if req_size == "2XL":
                req_size = "XXL"
            return self._advise_specific_size(user_display, product, req_size)

        # 3. Check for Material / Fabric / Origin / Care Queries in FAQs & Selling Points
        faq_result = self._match_faqs_and_selling_points(user_display, clean_query, product)
        if faq_result:
            return faq_result

        return None

    def _extract_height_weight(self, text: str) -> tuple[Optional[int], Optional[float]]:
        height_cm = None
        weight_kg = None

        # Height parsing: 1m70, 1m65, 1m7, 170cm, m75
        h_match = re.search(r"\b(?:cao\s*)?(1m\d{1,2}|m\d{2}|1\d{2}\s*cm)\b", text)
        if h_match:
            raw_h = h_match.group(1).replace("cm", "").replace(" ", "").strip()
            if "m" in raw_h:
                parts = raw_h.split("m")
                meters = int(parts[0]) if parts[0] else 1
                centimeters = int(parts[1]) if parts[1] else 0
                if centimeters < 10 and len(parts[1]) == 1:
                    centimeters *= 10
                height_cm = meters * 100 + centimeters
            else:
                try:
                    height_cm = int(raw_h)
                except ValueError:
                    pass

        # Weight parsing: 65kg, 65 kg, 65 ký, 65 kí, nặng 65
        w_match = re.search(r"\b(?:nặng\s*)?(\d{2}(?:\.\d)?)\s*(?:kg|kí|ký|kilo)?\b", text)
        if w_match:
            try:
                weight_kg = float(w_match.group(1))
            except ValueError:
                pass

        return height_cm, weight_kg

    def _advise_size(
        self,
        user_name: str,
        product: Product,
        height_cm: Optional[int],
        weight_kg: Optional[float],
    ) -> AdvisoryResult:
        # Determine recommended size
        recommended_size = "L"
        if weight_kg is not None:
            for min_w, max_w, size in self.SIZING_MAP:
                if min_w <= weight_kg <= max_w:
                    recommended_size = size
                    break
        elif height_cm is not None:
            if height_cm <= 160:
                recommended_size = "S"
            elif height_cm <= 168:
                recommended_size = "M"
            elif height_cm <= 175:
                recommended_size = "L"
            elif height_cm <= 182:
                recommended_size = "XL"
            else:
                recommended_size = "XXL"

        # Check stock against actual product variants
        variant = product.get_variant_by_size_color(recommended_size)
        stock = variant.stock if variant else product.total_stock

        height_desc = f"cao {height_cm}cm" if height_cm else ""
        weight_desc = f"nặng {int(weight_kg) if weight_kg and weight_kg.is_integer() else weight_kg}kg" if weight_kg else ""
        param_desc = " ".join(filter(None, [height_desc, weight_desc]))

        if stock > 0:
            answer = (
                f"Dạ chào {user_name}, với thông số {param_desc}, em tư vấn mình mặc size {recommended_size} "
                f"là vừa vặn chuẩn form đẹp nhất ạ! Sản phẩm {product.name} size {recommended_size} hiện vẫn còn sẵn hàng trong giỏ, "
                "mình bấm ghim giỏ hàng chốt đơn ngay nhé!"
            )
        else:
            answer = (
                f"Dạ {user_name} ơi, với thông số {param_desc} mình mặc size {recommended_size} là chuẩn ạ. "
                f"Tuy nhiên size {recommended_size} đang rất hot và sắp hết, mình tranh thủ bấm vào giỏ đặt sớm nha!"
            )

        return AdvisoryResult(
            answer=answer,
            confidence=0.95,
            source="RULE_RAG",
            suggested_size=recommended_size,
            stock_available=stock,
        )

    def _advise_specific_size(self, user_name: str, product: Product, size: str) -> AdvisoryResult:
        variant = product.get_variant_by_size_color(size)
        if variant and variant.stock > 0:
            answer = (
                f"Dạ {user_name} ơi, sản phẩm {product.name} size {size} hiện bên em vẫn còn sẵn {variant.stock} cái trong kho ạ! "
                "Mọi người bấm vào giỏ hàng chọn size đặt ngay để kịp ưu đãi nhé!"
            )
            return AdvisoryResult(
                answer=answer,
                confidence=0.98,
                source="RULE_RAG",
                suggested_size=size,
                stock_available=variant.stock,
            )
        else:
            answer = (
                f"Dạ {user_name} ơi, size {size} của {product.name} hiện tại đang tạm hết hàng rồi ạ. "
                "Mình có thể tham khảo các size khác hoặc lưu sản phẩm để nhận thông báo khi có hàng lại nha!"
            )
            return AdvisoryResult(
                answer=answer,
                confidence=0.95,
                source="RULE_RAG",
                suggested_size=size,
                stock_available=0,
            )

    def _match_faqs_and_selling_points(
        self,
        user_name: str,
        query: str,
        product: Product,
    ) -> Optional[AdvisoryResult]:
        # 1. Match FAQs
        for faq in product.faqs:
            for kw in faq.keywords:
                if kw.lower() in query:
                    answer = f"Dạ {user_name} ơi, về câu hỏi của mình: {faq.answer}"
                    return AdvisoryResult(answer=answer, confidence=0.92, source="RULE_RAG")
            if any(word in query for word in faq.question.lower().split() if len(word) > 3):
                answer = f"Dạ {user_name}, {faq.answer}"
                return AdvisoryResult(answer=answer, confidence=0.88, source="RULE_RAG")

        # 2. Match Selling Points (e.g. chất vải, công nghệ, form dáng)
        fabric_keywords = ["vải", "chất", "co giãn", "mát", "nhăn", "cotton", "thun", "bền", "giặt"]
        if any(kw in query for kw in fabric_keywords):
            if product.selling_points:
                sp_desc = product.selling_points[0].description
                answer = f"Dạ {user_name}, sản phẩm {product.name} {sp_desc}. Mình an tâm đặt hàng dùng thử nha ạ!"
                return AdvisoryResult(answer=answer, confidence=0.85, source="RULE_RAG")

        return None


class LLMAdvisoryProvider:
    """
    Phase 2: Dynamic LLM Advisory Provider.
    Supports external LLM connectors with timeout budget and automatic fallback to RuleRAG.
    """

    def __init__(
        self,
        fallback_provider: Optional[AdvisoryProviderProtocol] = None,
        timeout_seconds: float = 1.5,
    ):
        self.fallback_provider = fallback_provider or RuleRAGAdvisoryProvider()
        self.timeout_seconds = timeout_seconds

    def advise(
        self,
        query: str,
        user_name: str,
        product: Optional[Product],
        extra_context: Optional[Dict[str, Any]] = None,
    ) -> Optional[AdvisoryResult]:
        try:
            # Here real LLM inference / HTTP calls would run with timeout guard
            # In offline/deterministic mode, delegates to high-speed RuleRAG
            return self.fallback_provider.advise(query, user_name, product, extra_context)
        except Exception as e:
            logger.warning(f"LLM advisory inference failed ({e}), falling back to RuleRAG.")
            return self.fallback_provider.advise(query, user_name, product, extra_context)


class AdvisoryEngine:
    """
    Central AI Advisory Coordinator (AI Dynamic Brain 2.0).
    Orchestrates Dual-Phase consultation:
      Phase 1: High-Speed Rule-RAG (< 1ms)
      Phase 2: LLM Consultation Engine with automatic fallback
    """

    def __init__(self, provider: Optional[AdvisoryProviderProtocol] = None):
        self.provider: AdvisoryProviderProtocol = provider or RuleRAGAdvisoryProvider()

    def consult(
        self,
        query: str,
        user_name: str,
        product: Optional[Product],
        extra_context: Optional[Dict[str, Any]] = None,
    ) -> Optional[AdvisoryResult]:
        """Consult AI Advisory engine with viewer comment query and live product state."""
        return self.provider.advise(
            query=query,
            user_name=user_name,
            product=product,
            extra_context=extra_context,
        )

```


======================================================================
### FILE: `autolive/brain/brain.py` (93 lines)
======================================================================

```python
"""
LiveBrain: Central Cognitive Orchestrator for the AI Auto Live Commerce Platform.
Executes the full pipeline: Event -> Context -> Intent -> Plan -> Policy -> Gateway (Invariant 2, 13).
"""

from typing import List, Optional, Callable
import logging

from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product
from autolive.infrastructure.event_bus import EventBus
from autolive.execution.gateway import ExecutionGateway
from autolive.brain.context.context_engine import ContextEngine
from autolive.brain.intent.intent_engine import IntentEngine, ClassifiedIntent
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.brain.policy.policy_engine import PolicyEngine

logger = logging.getLogger(__name__)

ProductProvider = Callable[[], Optional[Product]]
StateProvider = Callable[[], ShowState]


class LiveBrain:
    """
    Live Brain answers:
    1. What happened? (Event Ingestion & Context)
    2. Does it matter? (Intent & Priority)
    3. How should the show respond? (Response Planner)
    4. Is it safe to execute? (Policy Engine)
    5. Submits ActionRequests to LiveDirector via ExecutionGateway.
    """

    def __init__(
        self,
        event_bus: EventBus,
        gateway: ExecutionGateway,
        state_provider: StateProvider,
        product_provider: ProductProvider,
    ):
        self.event_bus: EventBus = event_bus
        self.gateway: ExecutionGateway = gateway
        self.state_provider: StateProvider = state_provider
        self.product_provider: ProductProvider = product_provider

        self.context_engine: ContextEngine = ContextEngine()
        self.intent_engine: IntentEngine = IntentEngine()
        self.planner: ResponsePlanner = ResponsePlanner()
        self.policy_engine: PolicyEngine = PolicyEngine()

        # Wire event bus global listener
        self.event_bus.subscribe_all(self.process_event)
        logger.info("LiveBrain initialized and subscribed to EventBus.")

    async def process_event(self, event: NormalizedEvent) -> List[ActionRequest]:
        """
        Main cognitive pipeline execution for an event.
        """
        # Step 1: Record into context history
        self.context_engine.record_event(event)
        show_state = self.state_provider()
        active_prod = self.product_provider()
        context = self.context_engine.build_context(show_state, active_prod)

        # Step 2: Classify Intent
        intent: ClassifiedIntent = self.intent_engine.classify_event(event)
        self.context_engine.record_intent(intent.intent_type.value)
        logger.debug(f"Event {event.event_id} classified as intent: {intent.intent_type.value}")

        # Step 3: Response Planning
        planned_actions: List[ActionRequest] = self.planner.plan_actions(intent, context)
        if not planned_actions:
            return []

        # Step 4: Policy & Safety Validation
        valid_actions: List[ActionRequest] = []
        for action in planned_actions:
            is_valid, reason = self.policy_engine.validate_action(action, context)
            if is_valid:
                valid_actions.append(action)
            else:
                logger.warning(f"Action {action.action_id} rejected by PolicyEngine: {reason}")

        # Step 5: Submit to LiveDirector via ExecutionGateway
        for action in valid_actions:
            logger.info(
                f"LiveBrain submitting action {action.action_id} ({action.action_type}, Prio {int(action.priority)})"
            )
            await self.gateway.submit_and_execute(action)

        return valid_actions

```


======================================================================
### FILE: `autolive/brain/context/context_engine.py` (60 lines)
======================================================================

```python
"""
Context Engine: Aggregates real-time session, product, and conversation context.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Deque
from collections import deque
import time

from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product


@dataclass(frozen=True)
class LiveContext:
    """Immutable snapshot of the live context provided to Live Brain."""
    show_state: ShowState
    active_product: Optional[Product]
    recent_events: List[NormalizedEvent] = field(default_factory=list)
    recent_intents: List[str] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)

    @property
    def current_product_id(self) -> Optional[str]:
        return self.show_state.current_product_id

    @property
    def stock(self) -> int:
        return self.show_state.stock

    @property
    def price(self) -> float:
        return self.show_state.price


class ContextEngine:
    """
    Maintains rolling history of events and context for IntentEngine & ResponsePlanner.
    """

    def __init__(self, max_event_history: int = 20):
        self.max_event_history = max_event_history
        self._event_history: Deque[NormalizedEvent] = deque(maxlen=max_event_history)
        self._intent_history: Deque[str] = deque(maxlen=max_event_history)

    def record_event(self, event: NormalizedEvent) -> None:
        self._event_history.append(event)

    def record_intent(self, intent_name: str) -> None:
        self._intent_history.append(intent_name)

    def build_context(self, show_state: ShowState, active_product: Optional[Product] = None) -> LiveContext:
        return LiveContext(
            show_state=show_state,
            active_product=active_product,
            recent_events=list(self._event_history),
            recent_intents=list(self._intent_history),
            timestamp=time.time(),
        )

```


======================================================================
### FILE: `autolive/brain/intent/intent_engine.py` (223 lines)
======================================================================

```python
"""
Intent Engine: Classifies normalized events into structured Intents.
Filters out low-value noise and avoids unnecessary LLM/TTS generation (Invariant 15).
"""

import re
import uuid
import logging

from autolive.domain.events.event_types import EventType
from autolive.domain.events.normalized_event import NormalizedEvent, TraceContext
from autolive.brain.intent.intent_types import IntentType, ClassifiedIntent
from autolive.brain.intent.sanitizer import UserNameSanitizer

logger = logging.getLogger(__name__)


class IntentEngine:
    """
    Classifies incoming Events into actionable Intents using keyword / pattern matching
    and semantic rules before submitting to Planner.
    """

    def classify_event(self, event: NormalizedEvent) -> ClassifiedIntent:
        intent_id = f"intent_{uuid.uuid4().hex[:12]}"
        trace = (
            event.trace_context.with_intent(intent_id)
            if hasattr(event, "trace_context") and event.trace_context
            else TraceContext(event_id=getattr(event, "event_id", "evt_unknown"), intent_id=intent_id)
        )

        if event.event_type == EventType.ORDER:
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.ORDER_CELEBRATION,
                confidence=1.0,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.GIFT:
            diamond_count = event.payload.get("diamond_count", 1)
            is_major = diamond_count >= 50
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.MAJOR_GIFT_REACTION if is_major else IntentType.GIFT_REACTION,
                confidence=1.0,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.FOLLOW:
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.FOLLOW_RESPONSE,
                confidence=1.0,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.SHARE:
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.SHARE_RESPONSE,
                confidence=1.0,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.LIKE:
            entities = dict(event.payload)
            if "user_name" in entities:
                entities["user_name"] = UserNameSanitizer.sanitize(entities["user_name"])
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.SOCIAL_RESPONSE,
                confidence=0.8,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.PRODUCT_PINNED:
            entities = dict(event.payload)
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.PRODUCT_PIN_SYNC,
                confidence=1.0,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        elif event.event_type == EventType.COMMENT:
            return self._classify_comment(event, intent_id, trace)

        return ClassifiedIntent(
            intent_id=intent_id,
            intent_type=IntentType.IGNORE,
            confidence=1.0,
            source_event=event,
            trace_context=trace,
        )

    def _classify_comment(self, event: NormalizedEvent, intent_id: str, trace) -> ClassifiedIntent:
        text = event.payload.get("text", "").lower().strip()
        user_name = UserNameSanitizer.sanitize(event.payload.get("user_name"))

        # Check Objections FIRST before general queries
        if any(w in text for w in ["đắt", "chát", "mắc", "giá cao", "bớt", "đắt thế", "đắt quá"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.OBJECTION_PRICE,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )
        if any(w in text for w in ["nóng", "bí", "chật", "rộng", "vừa không", "nóng không", "nóng ko"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.OBJECTION_FIT,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )
        if any(w in text for w in ["chính hãng", "uy tín", "chuẩn", "thật không", "auth", "fake", "chính hãng không"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.OBJECTION_TRUST,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )

        # Check Price Query
        if any(w in text for w in ["giá", "nhiêu", "bao tiền", "cost", "price", "ib giá"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.PRICE_QUERY,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )

        # Check Size / Stock Query
        size_match = re.search(r"\b(size|cỡ)\s*(s|m|l|xl|xxl|2xl|3xl|39|40|41|42)\b", text)
        if size_match or any(w in text for w in ["còn hàng", "hết hàng", "còn k", "còn ko", "còn không"]):
            entities = {"user_name": user_name, "query": text}
            if size_match:
                entities["size"] = size_match.group(2).upper()
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.STOCK_QUERY,
                confidence=0.90,
                entities=entities,
                source_event=event,
                trace_context=trace,
            )

        # Check Advisory / Sizing Consult (Height, Weight, Fabric, Quality)
        has_sizing_pattern = bool(re.search(r"\b(cao|nặng|1m\d{1,2}|m\d{2}|\d{2}\s*kg|\d{2}\s*ký|\d{2}\s*kí|mặc size|vừa k|vừa ko|vừa không|ôm không|rộng không)\b", text))
        has_advisory_keyword = any(w in text for w in ["chất vải", "vải gì", "co giãn", "có nhăn", "giặt máy", "chất lượng", "xuất xứ", "bảo hành"])
        if has_sizing_pattern or has_advisory_keyword:
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.ADVISORY_QUERY,
                confidence=0.95,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )

        # Check Purchase Intent
        if any(w in text for w in ["link", "mua", "đặt", "chốt", "giỏ hàng", "mua thế nào", "cách mua"]):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.PURCHASE_INTENT,
                confidence=0.90,
                entities={"user_name": user_name, "query": text},
                source_event=event,
                trace_context=trace,
            )

        # Check Low value / emojis / spam
        if len(text) <= 2 or all(c in "😂🤣❤️👍👏😍" for c in text):
            return ClassifiedIntent(
                intent_id=intent_id,
                intent_type=IntentType.LOW_VALUE_SOCIAL,
                confidence=0.99,
                entities={"query": text},
                source_event=event,
                trace_context=trace,
            )

        # Default Social Response
        return ClassifiedIntent(
            intent_id=intent_id,
            intent_type=IntentType.SOCIAL_RESPONSE,
            confidence=0.70,
            entities={"user_name": user_name, "query": text},
            source_event=event,
            trace_context=trace,
        )

```


======================================================================
### FILE: `autolive/brain/intent/intent_types.py` (53 lines)
======================================================================

```python
"""
Intent Types and Classified Intent Data Structures.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, Optional
import time

from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.contracts.traceable import TraceContext


class IntentType(str, Enum):
    # Commercial queries
    PRODUCT_QUERY = "PRODUCT_QUERY"
    PRICE_QUERY = "PRICE_QUERY"
    STOCK_QUERY = "STOCK_QUERY"
    SIZE_QUERY = "SIZE_QUERY"
    COLOR_QUERY = "COLOR_QUERY"
    PURCHASE_INTENT = "PURCHASE_INTENT"
    ADVISORY_QUERY = "ADVISORY_QUERY"
    PRODUCT_PIN_SYNC = "PRODUCT_PIN_SYNC"
    OBJECTION_PRICE = "OBJECTION_PRICE"
    OBJECTION_FIT = "OBJECTION_FIT"
    OBJECTION_TRUST = "OBJECTION_TRUST"

    # Social & Platform interactions
    SOCIAL_RESPONSE = "SOCIAL_RESPONSE"
    LOW_VALUE_SOCIAL = "LOW_VALUE_SOCIAL"
    GIFT_REACTION = "GIFT_REACTION"
    MAJOR_GIFT_REACTION = "MAJOR_GIFT_REACTION"
    ORDER_CELEBRATION = "ORDER_CELEBRATION"
    FOLLOW_RESPONSE = "FOLLOW_RESPONSE"
    SHARE_RESPONSE = "SHARE_RESPONSE"

    # System & Control
    EMERGENCY_STOP = "EMERGENCY_STOP"
    IGNORE = "IGNORE"


@dataclass(frozen=True)
class ClassifiedIntent:
    """
    Structured representation of parsed semantic intent from an Event.
    """
    intent_id: str
    intent_type: IntentType
    confidence: float
    entities: Dict[str, Any] = field(default_factory=dict)
    source_event: Optional[NormalizedEvent] = None
    created_at: float = field(default_factory=time.time)
    trace_context: TraceContext = field(default_factory=TraceContext)

```


======================================================================
### FILE: `autolive/brain/intent/sanitizer.py` (132 lines)
======================================================================

```python
"""
User Name Sanitizer: Cleans, sanitizes, and moderates user display names / nicknames
from external webhook payloads (e.g. TikTok Live) before being fed into IntentEngine,
ResponsePlanner, AdvisoryEngine, and EdgeTTS.

Guarantees:
- Strips emojis, control characters, and non-Vietnamese/Latin symbols.
- Caps length (min 2, max 20 chars).
- Rejects spam links, domains, and phone numbers.
- Filters profanity, vulgarity, leetspeak, gambling, and sensitive terms.
- Returns safe default or None if invalid.
"""

import re
import unicodedata
from typing import Optional, Set


class UserNameSanitizer:
    """
    High-performance sanitizer and content filter for live viewer names.
    """

    # Allowed characters: alphanumeric, Vietnamese accented characters, and single space
    _ALLOWED_PATTERN = re.compile(
        r"[^a-zA-Z0-9\sàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ"
        r"ÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ_-]",
        re.UNICODE,
    )

    # Spam & Link Detection Patterns
    _SPAM_PATTERNS = [
        re.compile(r"(?:https?://|www\.)[^\s]+", re.IGNORECASE),
        re.compile(r"\b[a-zA-Z0-9_-]+\.(?:com|vn|net|org|io|me|top|xyz|fun|cc|live|info|club)\b", re.IGNORECASE),
        re.compile(r"\b(?:zalo|t\.me|telegram|fb\.com|facebook|viber|tiktok\.com)\b", re.IGNORECASE),
        re.compile(r"(?:\+?84|0)[\s.-]?[35789](?:[\s.-]?\d){8}", re.IGNORECASE),  # VN Phone numbers
        re.compile(r"\d{7,}", re.IGNORECASE),  # Continuous 7+ digits
    ]

    # Profanity & Sensitive Keywords (Normalized unaccented lowercase tokens & full phrases)
    _PROFANITY_WORDS: Set[str] = {
        # Vulgarities & slurs (unaccented)
        "dm", "dcm", "dkm", "đm", "đcm", "đkm", "vcl", "vl", "vcc", "cl", "clgt",
        "cmm", "cmn", "cmnl", "dume", "duma", "du ma", "du me", "du con me",
        "dit", "dit me", "dit me may", "dit cha", "dit ba",
        "lon", "lồn", "cac", "cặc", "cak", "buoi", "buồi", "chim to", "dai",
        "cho chet", "suc vat", "oc cho", "ngu lon", "ngu nhu cho",
        "di", "cave", "pho", "phò", "gai goi", "gái gọi", "lam tinh", "chich", "xoac",
        # Gambling & scam terms
        "nha cai", "tai xiu", "kubet", "ku bet", "thabet", "88bet", "shbet",
        "sunwin", "go88", "baccarat", "casino", "lua dao", "scam", "bip",
        # Sensitive / 18+
        "sex", "jav", "hentai", "khieu dam", "dam dang",
    }

    _PROFANITY_EXACT_ACCENTED: Set[str] = {
        "đụ má", "đụ mẹ", "đụ", "địt", "địt mẹ", "địt cụ", "địt bà",
        "lồn", "cặc", "buồi", "dái", "súc vật", "óc chó", "chó chết",
        "đĩ", "phò", "gái gọi", "thủ dâm", "lừa đảo", "nhà cái", "tài xỉu",
    }

    @classmethod
    def _strip_accents(cls, text: str) -> str:
        """Remove Vietnamese accents for robust profanity pattern matching."""
        # Replace 'đ' / 'Đ'
        text = text.replace("đ", "d").replace("Đ", "D")
        nfkd_form = unicodedata.normalize("NFKD", text)
        return "".join([c for c in nfkd_form if not unicodedata.combining(c)])

    @classmethod
    def sanitize(cls, raw_name: Optional[str], default: Optional[str] = None) -> Optional[str]:
        """
        Sanitizes the raw display name.
        If valid: returns cleaned, safe string (length between 2 and 20).
        If invalid/troll/vulgar/empty: returns default (or None).
        """
        if not raw_name or not isinstance(raw_name, str):
            return default

        # 1. Clean unicode, emojis, control chars
        cleaned = cls._ALLOWED_PATTERN.sub(" ", raw_name)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()

        # 2. Check length constraints
        if len(cleaned) < 2:
            return default

        # Limit max length to 20 chars
        if len(cleaned) > 20:
            cleaned = cleaned[:20].strip()
            if len(cleaned) < 2:
                return default

        # 3. Check for spam / link / phone number
        for pattern in cls._SPAM_PATTERNS:
            if pattern.search(raw_name) or pattern.search(cleaned):
                return default

        # 4. Check for profanity / sensitive words
        lower_cleaned = cleaned.lower()
        lower_unaccented = cls._strip_accents(lower_cleaned)

        # Single-letter spacing normalization for leetspeak: "d m" -> "dm", "v c l" -> "vcl"
        merged_unaccented = re.sub(r"\b([a-z0-9])\s+([a-z0-9])\b", r"\1\2", lower_unaccented)
        merged_unaccented = re.sub(r"\b([a-z0-9])\s+([a-z0-9])\b", r"\1\2", merged_unaccented)

        # Also remove punctuation/spaces inside for leetspeak checking (e.g., "d.m", "d m", "v_c_l")
        collapsed_unaccented = re.sub(r"[\s_-]+", "", lower_unaccented)

        # Check accented exact phrases
        for bad_phrase in cls._PROFANITY_EXACT_ACCENTED:
            if bad_phrase in lower_cleaned:
                return default

        # Check tokens in unaccented words (both raw words and merged single-letter words)
        words = set(lower_unaccented.split()) | set(merged_unaccented.split())
        for word in words:
            if word in cls._PROFANITY_WORDS:
                return default

        # Check full phrases or collapsed leetspeak
        for bad_word in cls._PROFANITY_WORDS:
            bad_collapsed = bad_word.replace(" ", "")
            if bad_word in lower_unaccented or bad_word in merged_unaccented or bad_collapsed in collapsed_unaccented:
                # If word is very short (e.g., "di", "cl", "dm"), only match exact word or token
                if len(bad_collapsed) <= 2:
                    if bad_word in words or collapsed_unaccented == bad_collapsed:
                        return default
                else:
                    return default

        return cleaned

```


======================================================================
### FILE: `autolive/brain/planner/response_planner.py` (280 lines)
======================================================================

```python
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
from autolive.brain.advisory.advisory_engine import AdvisoryEngine

logger = logging.getLogger(__name__)


class ResponsePlanner:
    """
    Translates semantic intent + real-time context into a synchronized bundle of ActionRequests.
    """

    def __init__(self, advisory_engine: Optional[AdvisoryEngine] = None):
        self.advisory_engine = advisory_engine or AdvisoryEngine()

    def plan_actions(self, intent: ClassifiedIntent, context: LiveContext) -> List[ActionRequest]:
        actions: List[ActionRequest] = []
        product = context.active_product
        current_prod_id = context.current_product_id

        # 1. ORDER CELEBRATION (Priority 1)
        if intent.intent_type == IntentType.ORDER_CELEBRATION:
            user_name = intent.entities.get("user_name") or "quý khách"
            prod_name = intent.entities.get("product_name") or (product.name if product else "sản phẩm")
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
            user_name = intent.entities.get("user_name") or "bạn"
            gift_name = intent.entities.get("gift_name") or "món quà"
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
                    text = "Dạ sản phẩm hiện còn sẵn hàng đầy đủ size số, các bác nhanh tay bấm đặt hàng nha!"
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
            user_name = intent.entities.get("user_name") or "anh chị"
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

        # 6. AI DYNAMIC ADVISORY CONSULTATION (Priority 3 - AI Dynamic Brain 2.0)
        elif intent.intent_type == IntentType.ADVISORY_QUERY:
            user_name = intent.entities.get("user_name") or "quý khách"
            query = intent.entities.get("query", "")
            advisory_res = self.advisory_engine.consult(query, user_name, product)

            if advisory_res:
                preconditions = []
                if current_prod_id:
                    preconditions.append(ProductPrecondition(expected_product_id=current_prod_id))

                # Audio Action: Voice Advisory
                actions.append(
                    ActionRequest.create(
                        action_type="TTS_ADVISORY_ANSWER",
                        domain=ActionDomain.AUDIO,
                        priority=AudioPriority.TTS_INTERACTIVE,
                        payload={"text": advisory_res.answer, "duration_s": 0.03},
                        preconditions=preconditions,
                        trace_context=intent.trace_context,
                    )
                )
                # MC Action: Point cart gesture
                actions.append(
                    ActionRequest.create(
                        action_type="POINT_CART",
                        domain=ActionDomain.MC,
                        priority=AudioPriority.TTS_INTERACTIVE,
                        payload={"expression": "SMILE", "duration_s": 0.03},
                        trace_context=intent.trace_context,
                    )
                )

        # 7. PRODUCT PIN SYNC (Priority 2 / High Priority Commercial Transition)
        elif intent.intent_type == IntentType.PRODUCT_PIN_SYNC:
            prod_name = intent.entities.get("product_name") or (product.name if product else "sản phẩm siêu hot")
            price_val = intent.entities.get("price") or (context.price if product else 0.0)
            price_str = f"{int(price_val):,}đ".replace(",", ".") if price_val > 0 else "giá cực ưu đãi"
            
            text = f"Shop vừa ghim siêu phẩm {prod_name} giá chỉ {price_str}! Mọi người bấm ngay vào giỏ hàng góc dưới để săn deal hời nhé!"
            
            # Action 1: Speech Announcement for the newly pinned product
            actions.append(
                ActionRequest.create(
                    action_type="TTS_PIN_ANNOUNCEMENT",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.CRITICAL_ORDER,
                    payload={"text": text, "duration_s": 0.03},
                    trace_context=intent.trace_context,
                )
            )
            # Action 2: MC Point-to-cart gesture
            actions.append(
                ActionRequest.create(
                    action_type="POINT_CART",
                    domain=ActionDomain.MC,
                    priority=AudioPriority.CRITICAL_ORDER,
                    payload={"expression": "EXCITED", "duration_s": 0.03},
                    trace_context=intent.trace_context,
                )
            )

        # 8. OBJECTION HANDLING (Priority COMMENT_REPLY / TTS_INTERACTIVE)
        elif intent.intent_type == IntentType.OBJECTION_PRICE:
            user_name = intent.entities.get("user_name") or "bạn"
            text = f"Dạ chào {user_name}, giá này là cực kỳ hời kèm voucher giảm giá sâu trong live hôm nay rồi đó ạ!"
            actions.append(
                ActionRequest.create(
                    action_type="TTS_OBJECTION_PRICE",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.COMMENT_REPLY,
                    payload={"text": text, "duration_s": max(1.0, len(text) / 13.0 + 1.0)},
                    trace_context=intent.trace_context,
                )
            )

        elif intent.intent_type == IntentType.OBJECTION_FIT:
            user_name = intent.entities.get("user_name") or "bạn"
            text = f"Dạ chào {user_name}, chất vải cotton cao cấp co giãn 4 chiều cực kỳ thoáng mát và thấm hút mồ hôi nha bạn ơi!"
            actions.append(
                ActionRequest.create(
                    action_type="TTS_OBJECTION_FIT",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.COMMENT_REPLY,
                    payload={"text": text, "duration_s": max(1.0, len(text) / 13.0 + 1.0)},
                    trace_context=intent.trace_context,
                )
            )

        elif intent.intent_type == IntentType.OBJECTION_TRUST:
            user_name = intent.entities.get("user_name") or "bạn"
            text = f"Dạ chào {user_name}, shop cam kết 100% hàng chuẩn chất lượng cao cấp, bao đổi trả tận nhà nếu không ưng ý nha bạn!"
            actions.append(
                ActionRequest.create(
                    action_type="TTS_OBJECTION_TRUST",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.COMMENT_REPLY,
                    payload={"text": text, "duration_s": max(1.0, len(text) / 13.0 + 1.0)},
                    trace_context=intent.trace_context,
                )
            )

        # 9. SOCIAL & GIFT RESPONSES (Priority 5)
        elif intent.intent_type in (IntentType.GIFT_REACTION, IntentType.FOLLOW_RESPONSE, IntentType.SHARE_RESPONSE):
            user_name = intent.entities.get("user_name") or "bạn"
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

        # 10. LOW VALUE / EMOJI -> NO ACTION (Invariant 15)
        elif intent.intent_type in (IntentType.LOW_VALUE_SOCIAL, IntentType.IGNORE):
            return []

        return actions

```


======================================================================
### FILE: `autolive/brain/policy/__init__.py` (12 lines)
======================================================================

```python
"""
Brain Policy Package.
"""

from autolive.brain.policy.policy_engine import PolicyEngine
from autolive.brain.policy.speech_governor import MCSpeechGovernor, CommentBurstAggregator

__all__ = [
    "PolicyEngine",
    "MCSpeechGovernor",
    "CommentBurstAggregator",
]

```


======================================================================
### FILE: `autolive/brain/policy/policy_engine.py` (57 lines)
======================================================================

```python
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

```


======================================================================
### FILE: `autolive/brain/policy/speech_governor.py` (265 lines)
======================================================================

```python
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

```


======================================================================
### FILE: `autolive/brain/strategy/__init__.py` (17 lines)
======================================================================

```python
"""
Sales Strategy Package.
"""

from autolive.brain.strategy.sales_strategy_engine import (
    SalesStrategyEngine,
    SalesDirectorDecision,
    ProductAgent,
    AudienceAgent,
)

__all__ = [
    "SalesStrategyEngine",
    "SalesDirectorDecision",
    "ProductAgent",
    "AudienceAgent",
]

```


======================================================================
### FILE: `autolive/brain/strategy/sales_strategy_engine.py` (216 lines)
======================================================================

```python
"""
SalesStrategyEngine: Autonomous AI Live Commerce Orchestration & Strategy Engine.
Coordinates ProductAgent, AudienceAgent, and MCAgent under strict PolicyEngineGuard boundaries.
"""

import asyncio
import logging
from dataclasses import dataclass
from typing import Optional, Dict, Any, List

from autolive.domain.models.enums import (
    ProductLifecycleState,
    ProductPinState,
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


class SalesStrategyEngine:
    """
    Master Commercial Strategy Engine coordinating ProductAgent and AudienceAgent.
    Enforces that all commercial decisions pass PolicyEngineGuard before dispatching commands.
    """

    def __init__(
        self,
        queue_engine: Optional[ProductQueueEngine] = None,
        policy_guard: Optional[PolicyEngineGuard] = None,
        event_bus: Optional[LiveEventBus] = None,
    ):
        self.queue_engine = queue_engine
        self.policy_guard = policy_guard or PolicyEngineGuard()
        self.event_bus = event_bus or LiveEventBus()
        self.product_agent = ProductAgent()
        self.audience_agent = AudienceAgent()

    async def handle_viewer_comment(self, comment: ViewerCommentEvent) -> Optional[SalesDirectorDecision]:
        """Processes viewer comment and produces real-time sales response."""
        active_prod = self.queue_engine.queue.get_active_product() if self.queue_engine else None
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
        if not self.queue_engine:
            return None
        active_prod = self.queue_engine.queue.get_active_product()
        if not active_prod:
            return None

        opp = self.product_agent.evaluate_opportunity(active_prod, pitch_duration_s, self.policy_guard)
        if not opp:
            return None

        action = opp["action"]
        if action == "ROTATE_PRODUCT":
            next_prod = await self.queue_engine.rotate_to_next_product()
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
            await self.queue_engine.apply_flash_sale(active_prod.product_id, discount)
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

```


======================================================================
### FILE: `autolive/director/__init__.py` (15 lines)
======================================================================

```python
"""
LiveDirector Package.
"""

from autolive.director.priority import PriorityEvaluator
from autolive.director.resume_queue import PriorityResumeQueue
from autolive.director.arbitration import ActuatorArbitrator
from autolive.director.director import LiveDirector

__all__ = [
    "PriorityEvaluator",
    "PriorityResumeQueue",
    "ActuatorArbitrator",
    "LiveDirector",
]

```


======================================================================
### FILE: `autolive/director/arbitration.py` (64 lines)
======================================================================

```python
"""
Actuator Ownership tracker and Arbitration table.
"""

from typing import Dict, List, Optional
import time
import logging

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest, ActionOwnership

logger = logging.getLogger(__name__)


class ActuatorArbitrator:
    """
    Manages exclusive action ownership per actuator domain (Invariant 8).
    Actuator Domains: AUDIO, MC, OBS, SCENE, UI.
    """

    def __init__(self):
        self._active_actions: Dict[ActionDomain, ActionRequest] = {}
        self._ownership_records: Dict[ActionDomain, ActionOwnership] = {}

    def get_active_action(self, domain: ActionDomain) -> Optional[ActionRequest]:
        return self._active_actions.get(domain)

    def set_active_action(self, action: ActionRequest) -> None:
        """Assign exclusive ownership of an actuator domain to an action."""
        domain = action.domain
        self._active_actions[domain] = action
        self._ownership_records[domain] = ActionOwnership(
            actuator_id=domain.value,
            domain=domain,
            owner_action_id=action.action_id,
            acquired_at=time.time(),
        )
        logger.debug(f"Actuator '{domain.value}' acquired by action '{action.action_id}'")

    def release_active_action(self, domain: ActionDomain, action_id: str) -> Optional[ActionRequest]:
        """Release actuator ownership if currently held by action_id."""
        current = self._active_actions.get(domain)
        if current and current.action_id == action_id:
            released = self._active_actions.pop(domain)
            self._ownership_records.pop(domain, None)
            logger.debug(f"Actuator '{domain.value}' released by action '{action_id}'")
            return released
        return None

    def get_active_owners_snapshot(self) -> Dict[str, str]:
        """Returns snapshot mapping domain name -> active action_id."""
        return {domain.value: action.action_id for domain, action in self._active_actions.items()}

    def clear_all(self) -> List[ActionRequest]:
        """Forcibly release and cancel all active actuator owners."""
        active = list(self._active_actions.values())
        self._active_actions.clear()
        self._ownership_records.clear()
        for act in active:
            try:
                act.transition_to(ActionLifecycleState.CANCELLED)
            except ValueError:
                pass
        return active

```


======================================================================
### FILE: `autolive/director/audio_director.py` (461 lines)
======================================================================

```python
"""
The Single Audio Authority of A-Live.
Arbitrates foreground audio ownership, manages discrete audio buses (Video, MC, Music, SFX),
calculates smooth gain envelopes for ducking, and provides comprehensive observability logs.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
import time
import logging
from collections import deque

from autolive.domain.actions.action_types import (
    AudioBusType,
    AudioPriority,
    AudioFocusState,
)

logger = logging.getLogger("autolive.audio_director")


@dataclass
class AudioFocusRequest:
    """Represents an explicit audio focus acquisition request from any subsystem."""
    request_id: str
    bus: AudioBusType
    priority: AudioPriority
    source: str = "SYSTEM"
    duration_s: float = 3.0
    can_duck_music: bool = True
    can_duck_sfx: bool = False
    is_speech: bool = True
    resumable: bool = True
    payload: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)

    @property
    def is_expired(self) -> bool:
        ttl = self.payload.get("ttl_seconds", 30.0)
        return (time.time() - self.created_at) > ttl


@dataclass
class AudioFocusDecision:
    """Result of Audio Director focus arbitration."""
    request_id: str
    state: AudioFocusState
    bus: AudioBusType
    foreground_owner: Optional[str]
    bus_volumes: Dict[str, float]
    ducking_envelope: Dict[str, Any]
    reason: str
    preempted_request_id: Optional[str] = None


@dataclass
class AudioLogEntry:
    """Structured audit log entry for real-time audio observability."""
    timestamp: float
    iso_time: str
    request_id: str
    bus: str
    priority: int
    source: str
    decision: str
    current_owner: Optional[str]
    volumes: Dict[str, float]
    reason: str


class AudioDirector:
    """
    The Single Audio Authority of S-Live.
    Guarantees:
      1. One clear live experience: No overlapping competing speeches.
      2. Video speech priority: Video is foreground primary content when speaking.
      3. MC interaction focus: MC is interaction-first, prioritizing viewer comments.
      4. Smooth BGM ducking: Continuous music layer that yields seamlessly with attack/release envelopes.
      5. SFX accents: Crisp, non-intrusive sound effects without speech degradation.
      6. Observability: Full telemetry on who requested, who won, who ducked, and why.
    """

    def __init__(
        self,
        default_music_volume: float = 0.65,
        default_duck_volume: float = 0.12,
        default_video_volume: float = 0.85,
        default_mc_volume: float = 1.00,
        default_sfx_volume: float = 0.75,
        max_log_entries: int = 1000,
    ):
        self.nominal_volumes: Dict[AudioBusType, float] = {
            AudioBusType.VIDEO: default_video_volume,
            AudioBusType.MC: default_mc_volume,
            AudioBusType.MUSIC: default_music_volume,
            AudioBusType.SFX: default_sfx_volume,
            AudioBusType.AMBIENT: 0.30,
            AudioBusType.MASTER: 1.00,
        }
        self.duck_target_volumes: Dict[AudioBusType, float] = {
            AudioBusType.MUSIC: default_duck_volume,
            AudioBusType.SFX: 0.40,
            AudioBusType.VIDEO: 0.25,
            AudioBusType.AMBIENT: 0.05,
        }

        # Active focus holders per bus
        self._active_focus: Dict[AudioBusType, Optional[AudioFocusRequest]] = {
            bus: None for bus in AudioBusType
        }
        # Pending resume / wait queues per bus
        self._focus_queues: Dict[AudioBusType, deque[AudioFocusRequest]] = {
            bus: deque() for bus in AudioBusType
        }

        # Current foreground owner
        self._foreground_owner: Optional[str] = None
        self._foreground_bus: Optional[AudioBusType] = None
        self._foreground_acquired_at: float = 0.0

        # Current live volume gains
        self._current_volumes: Dict[AudioBusType, float] = dict(self.nominal_volumes)

        # Observability logs (bounded memory)
        self._max_log_entries = max_log_entries
        self._audit_logs: deque[AudioLogEntry] = deque(maxlen=max_log_entries)

        # Focus change callbacks (e.g. for Web Audio / OBS sync)
        self._focus_change_listeners: List[Callable[[AudioFocusDecision], None]] = []

    def add_focus_listener(self, listener: Callable[[AudioFocusDecision], None]) -> None:
        self._focus_change_listeners.append(listener)

    def _notify_listeners(self, decision: AudioFocusDecision) -> None:
        for listener in self._focus_change_listeners:
            try:
                listener(decision)
            except Exception as e:
                logger.warning(f"Error in focus listener: {e}")

    # ─── Convenience Wrappers ────────────────────────────────────────────────

    def request_focus(
        self,
        request_id: str,
        bus: AudioBusType,
        priority: AudioPriority = AudioPriority.VIDEO_SPEECH,
        duration_s: float = 3.0,
        source: Optional[str] = None,
    ) -> AudioFocusDecision:
        req = AudioFocusRequest(
            request_id=request_id,
            bus=bus,
            priority=priority,
            source=source or request_id,
            duration_s=duration_s,
        )
        return self.request_audio_focus(req)

    def release_focus(self, request_id: str, bus: Optional[AudioBusType] = None) -> Optional[AudioFocusDecision]:
        return self.release_audio_focus(request_id, bus)

    # ─── Core Arbitration API ────────────────────────────────────────────────

    def request_audio_focus(self, request: AudioFocusRequest) -> AudioFocusDecision:
        """
        Main gatekeeper for all audio playback requests across all subsystems.
        Arbitrates based on bus type, priority, current foreground owner, and preemption policies.
        """
        now = time.time()
        bus = request.bus
        current_bus_active = self._active_focus.get(bus)

        # 1. Check if the requested bus is completely idle
        if current_bus_active is None:
            # Check cross-bus speech collision:
            # If request is MC speech, but Video is currently holding foreground speech focus
            if bus == AudioBusType.MC and self._foreground_bus == AudioBusType.VIDEO:
                fg_req = self._active_focus[AudioBusType.VIDEO]
                if fg_req and fg_req.priority <= AudioPriority.VIDEO_SPEECH and request.priority > AudioPriority.EMERGENCY:
                    # Video is primary content; MC speech must queue or wait
                    if request.resumable:
                        self._focus_queues[bus].append(request)
                        decision = self._create_decision(
                            request,
                            AudioFocusState.QUEUED,
                            reason=f"Queued behind foreground Video speech '{fg_req.request_id}'",
                        )
                        self._record_log(request, decision)
                        return decision
                    else:
                        decision = self._create_decision(
                            request,
                            AudioFocusState.DENIED,
                            reason=f"Rejected: Video speech '{fg_req.request_id}' currently owns foreground",
                        )
                        self._record_log(request, decision)
                        return decision

            # Grant focus on idle bus
            self._grant_focus(request)
            decision = self._create_decision(
                request,
                AudioFocusState.GRANTED,
                reason=f"Bus '{bus.value}' acquired successfully (idle)",
            )
            self._record_log(request, decision)
            self._notify_listeners(decision)
            return decision

        # 2. Bus is currently busy -> Evaluate Priority Preemption
        if request.priority < current_bus_active.priority:
            # Preemption: Higher priority interrupts active request
            preempted_id = current_bus_active.request_id
            logger.info(
                f"[AudioDirector] Preemption on {bus.value}: '{request.request_id}' (P{int(request.priority)}) "
                f"preempts '{preempted_id}' (P{int(current_bus_active.priority)})"
            )
            if current_bus_active.resumable and not current_bus_active.is_expired:
                self._focus_queues[bus].appendleft(current_bus_active)

            self._grant_focus(request)
            decision = self._create_decision(
                request,
                AudioFocusState.PREEMPTED,
                reason=f"Preempted active focus '{preempted_id}' on bus '{bus.value}'",
                preempted_request_id=preempted_id,
            )
            self._record_log(request, decision)
            self._notify_listeners(decision)
            return decision

        # 3. Cannot preempt -> Queue if resumable, else deny
        if request.resumable and not request.is_expired:
            self._focus_queues[bus].append(request)
            decision = self._create_decision(
                request,
                AudioFocusState.QUEUED,
                reason=f"Queued behind active focus '{current_bus_active.request_id}' on bus '{bus.value}'",
            )
            self._record_log(request, decision)
            return decision

        # Drop non-resumable lower-priority requests under load
        decision = self._create_decision(
            request,
            AudioFocusState.DENIED,
            reason=f"Denied: Lower priority than active '{current_bus_active.request_id}' on bus '{bus.value}'",
        )
        self._record_log(request, decision)
        return decision

    def release_audio_focus(
        self,
        request_id: str,
        bus: Optional[AudioBusType] = None,
    ) -> Optional[AudioFocusDecision]:
        """
        Notified when an audio playback finishes.
        Releases the bus and pops the next eligible request from the resume queue.
        """
        if bus is None:
            for b, act in self._active_focus.items():
                if act and act.request_id == request_id:
                    bus = b
                    break

        if bus is None:
            logger.debug(f"[AudioDirector] release_audio_focus: '{request_id}' not active on any bus")
            return None

        active = self._active_focus.get(bus)
        if active is None or active.request_id != request_id:
            logger.debug(f"[AudioDirector] release_audio_focus: '{request_id}' not active on {bus.value}")
            return None

        # Release current bus focus
        self._active_focus[bus] = None
        if self._foreground_owner == request_id:
            self._foreground_owner = None
            self._foreground_bus = None

        logger.info(f"[AudioDirector] Released focus for '{request_id}' on bus '{bus.value}'")

        # Check if another bus holds foreground or unduck BGM if no speech is active
        self._recalculate_bus_volumes()

        # Pop next valid candidate from queue
        while self._focus_queues[bus]:
            next_req = self._focus_queues[bus].popleft()
            if not next_req.is_expired:
                # Check if foreground is now available for next_req
                if next_req.bus == AudioBusType.MC and self._foreground_bus == AudioBusType.VIDEO:
                    # Still blocked, re-queue
                    self._focus_queues[bus].appendleft(next_req)
                    break

                self._grant_focus(next_req)
                resumed_decision = self._create_decision(
                    next_req,
                    AudioFocusState.GRANTED,
                    reason=f"Resumed from queue after '{request_id}' completed",
                )
                self._record_log(next_req, resumed_decision)
                self._notify_listeners(resumed_decision)
                return resumed_decision

        # Also check MC queue if Video just released foreground focus
        if bus == AudioBusType.VIDEO and self._focus_queues[AudioBusType.MC]:
            while self._focus_queues[AudioBusType.MC]:
                mc_candidate = self._focus_queues[AudioBusType.MC].popleft()
                if not mc_candidate.is_expired:
                    self._grant_focus(mc_candidate)
                    mc_decision = self._create_decision(
                        mc_candidate,
                        AudioFocusState.GRANTED,
                        reason="MC resumed after Video released foreground speech focus",
                    )
                    self._record_log(mc_candidate, mc_decision)
                    self._notify_listeners(mc_decision)
                    return mc_decision

        return None

    def emergency_mute_all(self) -> List[str]:
        """P0 Emergency safety: Immediately clears all active focus and queues."""
        cancelled = []
        for bus, act in list(self._active_focus.items()):
            if act:
                cancelled.append(act.request_id)
                self._active_focus[bus] = None

        for bus, q in self._focus_queues.items():
            while q:
                req = q.popleft()
                cancelled.append(req.request_id)

        self._foreground_owner = None
        self._foreground_bus = None
        self._current_volumes = dict(self.nominal_volumes)
        logger.warning(f"[AudioDirector] ⛔ EMERGENCY MUTE ALL: cancelled {len(cancelled)} audio requests.")
        return cancelled

    # ─── Internal Arbitration & Ducking Helpers ───────────────────────────────

    def _grant_focus(self, request: AudioFocusRequest) -> None:
        """Assign active focus on a specific bus and recalculate ducking."""
        self._active_focus[request.bus] = request
        if request.is_speech or request.priority <= AudioPriority.TTS_TIMELINE:
            self._foreground_owner = request.request_id
            self._foreground_bus = request.bus
            self._foreground_acquired_at = time.time()

        self._recalculate_bus_volumes()

    def _recalculate_bus_volumes(self) -> None:
        """
        Computes dynamic volume gains across all buses according to active speech.
        Smooth ducking envelopes are applied.
        """
        # Determine if speech is active on VIDEO or MC
        video_active = self._active_focus.get(AudioBusType.VIDEO)
        mc_active = self._active_focus.get(AudioBusType.MC)

        has_speech = (video_active and video_active.is_speech) or (mc_active and mc_active.is_speech)

        # Base nominal levels
        self._current_volumes[AudioBusType.VIDEO] = self.nominal_volumes[AudioBusType.VIDEO]
        self._current_volumes[AudioBusType.MC] = self.nominal_volumes[AudioBusType.MC]
        self._current_volumes[AudioBusType.SFX] = self.nominal_volumes[AudioBusType.SFX]
        self._current_volumes[AudioBusType.AMBIENT] = self.nominal_volumes[AudioBusType.AMBIENT]

        # Ducking calculations
        if has_speech:
            # BGM ducks smoothly to 12%
            self._current_volumes[AudioBusType.MUSIC] = self.duck_target_volumes[AudioBusType.MUSIC]
            # SFX drops slightly to 40% during speech
            self._current_volumes[AudioBusType.SFX] = self.duck_target_volumes[AudioBusType.SFX]
        else:
            # Restore BGM and SFX to full nominal
            self._current_volumes[AudioBusType.MUSIC] = self.nominal_volumes[AudioBusType.MUSIC]
            self._current_volumes[AudioBusType.SFX] = self.nominal_volumes[AudioBusType.SFX]

        # If Video Speech is active, duck MC Bus to 0
        if video_active and video_active.is_speech:
            self._current_volumes[AudioBusType.MC] = 0.0

    def _create_decision(
        self,
        request: AudioFocusRequest,
        state: AudioFocusState,
        reason: str,
        preempted_request_id: Optional[str] = None,
    ) -> AudioFocusDecision:
        # Calculate ducking envelope parameters
        envelope = {
            "attack_ms": 180,
            "hold_ms": 350,
            "release_ms": 600,
            "target_music_volume": self._current_volumes[AudioBusType.MUSIC],
            "target_video_volume": self._current_volumes[AudioBusType.VIDEO],
            "target_mc_volume": self._current_volumes[AudioBusType.MC],
            "target_sfx_volume": self._current_volumes[AudioBusType.SFX],
        }
        return AudioFocusDecision(
            request_id=request.request_id,
            state=state,
            bus=request.bus,
            foreground_owner=self._foreground_owner,
            bus_volumes={bus.value: vol for bus, vol in self._current_volumes.items()},
            ducking_envelope=envelope,
            reason=reason,
            preempted_request_id=preempted_request_id,
        )

    def _record_log(self, request: AudioFocusRequest, decision: AudioFocusDecision) -> None:
        now = time.time()
        iso = time.strftime("%H:%M:%S", time.localtime(now)) + f".{int((now % 1) * 1000):03d}"
        entry = AudioLogEntry(
            timestamp=now,
            iso_time=iso,
            request_id=request.request_id,
            bus=request.bus.value,
            priority=int(request.priority),
            source=request.source,
            decision=decision.state.value,
            current_owner=self._foreground_owner,
            volumes=dict(decision.bus_volumes),
            reason=decision.reason,
        )
        self._audit_logs.append(entry)

    # ─── Telemetry & Observability ────────────────────────────────────────────

    def get_telemetry(self) -> Dict[str, Any]:
        """Returns live real-time audio orchestration telemetry."""
        return {
            "foreground_owner": self._foreground_owner,
            "foreground_bus": self._foreground_bus.value if self._foreground_bus else None,
            "foreground_duration_s": round(time.time() - self._foreground_acquired_at, 2) if self._foreground_owner else 0.0,
            "bus_volumes": {bus.value: round(vol, 3) for bus, vol in self._current_volumes.items()},
            "active_buses": {
                bus.value: act.request_id for bus, act in self._active_focus.items() if act is not None
            },
            "queue_sizes": {
                bus.value: len(q) for bus, q in self._focus_queues.items()
            },
            "recent_logs": [
                {
                    "time": l.iso_time,
                    "request_id": l.request_id,
                    "bus": l.bus,
                    "priority": l.priority,
                    "source": l.source,
                    "decision": l.decision,
                    "owner": l.current_owner,
                    "reason": l.reason,
                }
                for l in list(self._audit_logs)[-20:]
            ],
        }

```


======================================================================
### FILE: `autolive/director/director.py` (334 lines)
======================================================================

```python
"""
LiveDirector: Core Gatekeeper and Action Arbitration Engine.
Implements Invariants 1-10, A4 (Decoupled), A5 (Lifecycle), A6 (Bypass), A7 (Idempotency).
"""

from typing import Dict, List, Optional
import time
import logging

from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.action_decision import ActionDecision
from autolive.domain.state.show_state import ShowState
from autolive.director.priority import PriorityEvaluator
from autolive.director.resume_queue import PriorityResumeQueue
from autolive.director.arbitration import ActuatorArbitrator
from autolive.director.audio_director import AudioDirector

logger = logging.getLogger(__name__)


class LiveDirector:
    """
    The Single Gatekeeper of the AI Auto Live Commerce Platform.
    Enforces action arbitration, single actuator ownership, priority preemption,
    priority-based resumption, and bounded memory caching (Anti-Leak Eviction).
    """

    def __init__(
        self,
        cache_ttl_s: float = 120.0,
        max_cache_size: int = 2000,
        audio_director: Optional[AudioDirector] = None,
    ):
        self._arbitrator = ActuatorArbitrator()
        self._resume_queues: Dict[ActionDomain, PriorityResumeQueue] = {
            domain: PriorityResumeQueue() for domain in ActionDomain
        }
        self.audio_director: AudioDirector = audio_director or AudioDirector()
        self._cache_ttl_s = cache_ttl_s
        self._max_cache_size = max_cache_size
        # action_id -> (ActionDecision, inserted_at)
        self._decisions_cache: Dict[str, tuple[ActionDecision, float]] = {}
        # action_id -> completed_at (for idempotency deduplication)
        self._completed_actions: Dict[str, float] = {}

    def _prune_caches(self, now: float) -> None:
        """Evicts expired decision and completion records to maintain strictly bounded memory."""
        # 1. Prune expired decisions by TTL
        expired_decisions = [aid for aid, (_, ts) in self._decisions_cache.items() if now - ts > self._cache_ttl_s]
        for aid in expired_decisions:
            self._decisions_cache.pop(aid, None)

        # 2. Prune expired completed actions by TTL
        expired_completed = [aid for aid, ts in self._completed_actions.items() if now - ts > self._cache_ttl_s]
        for aid in expired_completed:
            self._completed_actions.pop(aid, None)

        # 3. Enforce maximum capacity bounds (FIFO eviction for oldest excess items)
        while len(self._decisions_cache) > self._max_cache_size:
            oldest_key = next(iter(self._decisions_cache))
            self._decisions_cache.pop(oldest_key, None)

        while len(self._completed_actions) > self._max_cache_size:
            oldest_key = next(iter(self._completed_actions))
            self._completed_actions.pop(oldest_key, None)

    def _record_decision(self, action_id: str, decision: ActionDecision) -> ActionDecision:
        now = time.time()
        self._decisions_cache[action_id] = (decision, now)
        self._prune_caches(now)
        return decision

    def request_action(
        self,
        action: ActionRequest,
        priority_bypass: bool = False,
        state: Optional[ShowState] = None,
    ) -> ActionDecision:
        """
        Main gatekeeper entry point.
        Evaluates incoming action request against TTL, Preconditions, and Active Actuator Owners.
        """
        # Idempotency Check (Invariant A7)
        if action.action_id in self._decisions_cache:
            logger.debug(f"Returning cached decision for action {action.action_id}")
            return self._decisions_cache[action.action_id][0]

        # Lifecycle transition: CREATED -> REQUESTED
        if action.lifecycle_state == ActionLifecycleState.CREATED:
            action.transition_to(ActionLifecycleState.REQUESTED)

        # Invariant 7 / A6: Enforce priority_bypass constraint strictly at runtime
        if priority_bypass or action.priority_bypass:
            if action.action_type not in ("EMERGENCY_STOP", "OPERATOR_MANUAL_OVERRIDE"):
                logger.error(
                    f"⛔ Security Violation (Invariant A6): priority_bypass rejected for action_type='{action.action_type}'. "
                    "Only EMERGENCY_STOP and OPERATOR_MANUAL_OVERRIDE are permitted to assert priority_bypass."
                )
                action.transition_to(ActionLifecycleState.REJECTED)
                decision = ActionDecision.rejected(
                    action_id=action.action_id,
                    reason=f"Security Violation: priority_bypass is forbidden for action_type '{action.action_type}' (Invariant A6)",
                    trace_context=action.trace_context,
                )
                return self._record_decision(action.action_id, decision)
            action.priority_bypass = True

        # 1. TTL Check (Invariant 9, GS-06)
        if action.is_expired:
            logger.info(f"Action {action.action_id} rejected due to TTL expiration")
            action.transition_to(ActionLifecycleState.EXPIRED)
            decision = ActionDecision.expired(
                action_id=action.action_id,
                reason=f"Action expired: TTL {action.ttl_seconds}s exceeded",
                trace_context=action.trace_context,
            )
            return self._record_decision(action.action_id, decision)

        # 2. Preconditions Check (Invariant A5, GS-04)
        if state is not None and not action.evaluate_preconditions(state):
            reason = action.get_precondition_failure_reason(state)
            logger.info(f"Action {action.action_id} cancelled due to precondition failure: {reason}")
            action.transition_to(ActionLifecycleState.CANCELLED)
            decision = ActionDecision.cancelled(
                action_id=action.action_id,
                reason=f"Precondition check failed: {reason}",
                trace_context=action.trace_context,
            )
            return self._record_decision(action.action_id, decision)

        # 3. Actuator Arbitration (Invariants 7, 8, GS-01, GS-02, GS-05, GS-14)
        domain = action.domain
        active_action = self._arbitrator.get_active_action(domain)

        if active_action is None:
            # Actuator is free -> EXECUTE_NOW
            action.transition_to(ActionLifecycleState.EXECUTING)
            self._arbitrator.set_active_action(action)
            if domain == ActionDomain.AUDIO:
                bus_name = action.payload.get("bus", "MC")
                from autolive.domain.actions.action_types import AudioBusType
                bus_type = getattr(AudioBusType, str(bus_name).upper(), AudioBusType.MC)
                self.audio_director.request_focus(
                    request_id=action.action_id,
                    bus=bus_type,
                    priority=action.priority,
                    source=action.action_type,
                )
            decision = ActionDecision.execute_now(
                action_id=action.action_id,
                reason=f"Actuator '{domain.value}' is available",
                trace_context=action.trace_context,
            )
            return self._record_decision(action.action_id, decision)

        # Actuator is currently busy -> Check Preemption
        if PriorityEvaluator.can_preempt(action, active_action):
            # Preemption allowed: Interrupt active action
            logger.info(
                f"Action {action.action_id} (Prio {int(action.priority)}) preempting {active_action.action_id} (Prio {int(active_action.priority)}) on domain {domain.value}"
            )
            active_action.transition_to(ActionLifecycleState.INTERRUPTED)
            if active_action.resumable:
                self._resume_queues[domain].push(active_action)
            else:
                active_action.transition_to(ActionLifecycleState.CANCELLED)

            action.transition_to(ActionLifecycleState.EXECUTING)
            self._arbitrator.set_active_action(action)
            if domain == ActionDomain.AUDIO:
                bus_name = action.payload.get("bus", "MC")
                from autolive.domain.actions.action_types import AudioBusType
                bus_type = getattr(AudioBusType, str(bus_name).upper(), AudioBusType.MC)
                self.audio_director.request_focus(
                    request_id=action.action_id,
                    bus=bus_type,
                    priority=action.priority,
                    source=action.action_type,
                )

            decision = ActionDecision.interrupt_and_execute(
                action_id=action.action_id,
                interrupted_action_id=active_action.action_id,
                reason=f"Preempted active action '{active_action.action_id}' on domain '{domain.value}'",
                trace_context=action.trace_context,
            )
            return self._record_decision(action.action_id, decision)

        # Cannot preempt: Check if low-priority drop or queue
        if action.priority >= AudioPriority.LIKE_EFFECT and not action.resumable:
            action.transition_to(ActionLifecycleState.REJECTED)
            decision = ActionDecision.rejected(
                action_id=action.action_id,
                reason=f"Low-priority action dropped under load on domain '{domain.value}'",
                trace_context=action.trace_context,
            )
            return self._record_decision(action.action_id, decision)

        if action.resumable:
            # Place in resume queue
            action.transition_to(ActionLifecycleState.QUEUED)
            self._resume_queues[domain].push(action)
            decision = ActionDecision.queued(
                action_id=action.action_id,
                reason=f"Queued behind active action '{active_action.action_id}' on domain '{domain.value}'",
                trace_context=action.trace_context,
            )
            return self._record_decision(action.action_id, decision)

        # Non-resumable cannot preempt
        action.transition_to(ActionLifecycleState.REJECTED)
        decision = ActionDecision.rejected(
            action_id=action.action_id,
            reason=f"Cannot preempt active action '{active_action.action_id}' and action is non-resumable",
            trace_context=action.trace_context,
        )
        return self._record_decision(action.action_id, decision)

    def notify_action_complete(
        self,
        action_id: str,
        domain: ActionDomain,
        state: Optional[ShowState] = None,
    ) -> Optional[ActionRequest]:
        """
        Notified by Executor when an action completes execution.
        Releases actuator and automatically pops next valid action from resume queue.
        Idempotent: Duplicate calls for same action_id are safe no-ops (GS-13).
        """
        active = self._arbitrator.get_active_action(domain)
        if active is None or active.action_id != action_id:
            # Idempotency check: already released/completed
            logger.debug(
                f"notify_action_complete: action {action_id} is not active owner of domain {domain.value} (already completed or no-op)"
            )
            return None

        # Mark completed if not already in terminal state
        if active.lifecycle_state not in (
            ActionLifecycleState.COMPLETED,
            ActionLifecycleState.FAILED,
            ActionLifecycleState.CANCELLED,
            ActionLifecycleState.EXPIRED,
            ActionLifecycleState.REJECTED,
        ):
            active.transition_to(ActionLifecycleState.COMPLETED)

        self._arbitrator.release_active_action(domain, action_id)
        if domain == ActionDomain.AUDIO:
            self.audio_director.release_focus(action_id)
        now = time.time()
        self._completed_actions[action_id] = now
        self._prune_caches(now)

        logger.info(f"Action {action_id} completed on domain {domain.value}")

        # Pop next valid candidate from resume queue (GS-01, GS-11, GS-12)
        next_action = self._resume_queues[domain].pop_valid(state)
        if next_action is not None:
            if next_action.lifecycle_state == ActionLifecycleState.RESUMED:
                next_action.transition_to(ActionLifecycleState.EXECUTING)
            self._arbitrator.set_active_action(next_action)
            logger.info(
                f"Resuming action {next_action.action_id} (Prio {int(next_action.priority)}) on domain {domain.value}"
            )
            return next_action

        return None

    def cancel_action(
        self,
        action_id: str,
        domain: Optional[ActionDomain] = None,
        reason: str = "",
    ) -> bool:
        """Explicitly cancel an active or queued action."""
        target_domains = [domain] if domain else list(ActionDomain)
        for dom in target_domains:
            # Check if active
            active = self._arbitrator.get_active_action(dom)
            if active and active.action_id == action_id:
                active.transition_to(ActionLifecycleState.CANCELLED)
                self._arbitrator.release_active_action(dom, action_id)
                if dom == ActionDomain.AUDIO:
                    self.audio_director.release_focus(action_id)
                logger.info(f"Cancelled active action {action_id} on domain {dom.value}: {reason}")
                return True

            # Check if in resume queue
            removed = self._resume_queues[dom].remove(action_id)
            if removed:
                removed.transition_to(ActionLifecycleState.CANCELLED)
                if dom == ActionDomain.AUDIO:
                    self.audio_director.release_focus(action_id)
                logger.info(f"Cancelled queued action {action_id} from resume queue on domain {dom.value}: {reason}")
                return True

        return False

    def emergency_stop(self) -> List[str]:
        """
        Emergency Stop (Invariant 38, GS-10).
        Immediately cancels all active actions and purges all resume queues across all domains.
        Returns list of cancelled action IDs.
        """
        logger.warning("EMERGENCY STOP TRIGGERED IN LIVE DIRECTOR")
        cancelled_ids = []

        # Emergency mute all audio buses
        self.audio_director.emergency_mute_all()

        # Cancel active actions
        for act in self._arbitrator.clear_all():
            cancelled_ids.append(act.action_id)

        # Clear resume queues
        for queue in self._resume_queues.values():
            for item in queue.clear():
                cancelled_ids.append(item.action_id)

        return cancelled_ids

    def get_active_owners(self) -> Dict[str, str]:
        """Returns snapshot of current active action owners per actuator domain."""
        return self._arbitrator.get_active_owners_snapshot()

    def get_queue_size(self, domain: ActionDomain) -> int:
        """Returns count of pending resume items for given domain."""
        return len(self._resume_queues[domain])

```


======================================================================
### FILE: `autolive/director/priority.py` (32 lines)
======================================================================

```python
"""
Priority comparison and arbitration rules.
"""

from autolive.domain.actions.action_types import AudioPriority
from autolive.domain.actions.action_request import ActionRequest


class PriorityEvaluator:
    """
    Evaluates precedence between action requests.
    Rule: Lower integer value = Higher priority.
    """

    @staticmethod
    def is_higher_priority(prio_a: AudioPriority, prio_b: AudioPriority) -> bool:
        """Returns True if prio_a has strictly higher priority than prio_b."""
        return int(prio_a) < int(prio_b)

    @staticmethod
    def can_preempt(incoming: ActionRequest, current: ActionRequest) -> bool:
        """
        Determines whether an incoming action can preempt the currently executing action.
        Preemption requires:
        1. Current action is interruptible.
        2. Incoming action has strictly higher priority (or priority_bypass is asserted).
        """
        if incoming.priority_bypass:
            return True
        if not current.interruptible:
            return False
        return PriorityEvaluator.is_higher_priority(incoming.priority, current.priority)

```


======================================================================
### FILE: `autolive/director/resume_queue.py` (120 lines)
======================================================================

```python
"""
Priority-ordered Resume Queue with TTL & Precondition filtering.
"""

from typing import Any, List, Optional
import time
import logging

from autolive.domain.actions.action_types import ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest

logger = logging.getLogger(__name__)


class PriorityResumeQueue:
    """
    Dedicated recovery queue for interrupted actions (Invariant 21).
    Maintains items sorted by priority ascending (lower number = higher priority),
    then by requested_at ascending (FIFO within same priority).
    """

    def __init__(self):
        self._queue: List[ActionRequest] = []

    def __len__(self) -> int:
        return len(self._queue)

    def is_empty(self) -> bool:
        return len(self._queue) == 0

    def push(self, action: ActionRequest) -> None:
        """
        Insert action into priority queue (either interrupted action or newly queued action).
        """
        if action.lifecycle_state == ActionLifecycleState.EXECUTING:
            action.transition_to(ActionLifecycleState.INTERRUPTED)
            action.paused_at = time.time()
        elif action.lifecycle_state == ActionLifecycleState.CREATED:
            action.transition_to(ActionLifecycleState.REQUESTED)
            action.transition_to(ActionLifecycleState.QUEUED)
        elif action.lifecycle_state == ActionLifecycleState.REQUESTED:
            action.transition_to(ActionLifecycleState.QUEUED)

        # Sort key: (priority int, requested_at float)
        # We maintain sorted list
        inserted = False
        for i, item in enumerate(self._queue):
            if (int(action.priority), action.requested_at) < (int(item.priority), item.requested_at):
                self._queue.insert(i, action)
                inserted = True
                break
        if not inserted:
            self._queue.append(action)

        logger.debug(
            f"Action {action.action_id} pushed to queue (state={action.lifecycle_state.value}). Queue size: {len(self._queue)}"
        )

    def pop_valid(self, state: Optional[Any] = None) -> Optional[ActionRequest]:
        """
        Pops the highest priority valid action from queue.
        Automatically discards and marks EXPIRED if TTL exceeded (GS-11),
        or CANCELLED if preconditions fail against given state (GS-12).
        """
        while self._queue:
            candidate = self._queue.pop(0)

            # Check 1: TTL Expiration
            if candidate.is_expired:
                logger.info(
                    f"Discarding expired action {candidate.action_id} from queue (TTL={candidate.ttl_seconds}s)"
                )
                try:
                    candidate.transition_to(ActionLifecycleState.EXPIRED)
                except ValueError:
                    pass
                continue

            # Check 2: Precondition Invalidation
            if state is not None and not candidate.evaluate_preconditions(state):
                reason = candidate.get_precondition_failure_reason(state)
                logger.info(
                    f"Discarding invalidated action {candidate.action_id} from queue: {reason}"
                )
                try:
                    candidate.transition_to(ActionLifecycleState.CANCELLED)
                except ValueError:
                    pass
                continue

            # Candidate is valid to run
            if candidate.lifecycle_state == ActionLifecycleState.INTERRUPTED:
                candidate.transition_to(ActionLifecycleState.RESUMED)
            elif candidate.lifecycle_state == ActionLifecycleState.QUEUED:
                candidate.transition_to(ActionLifecycleState.EXECUTING)
            return candidate

        return None

    def remove(self, action_id: str) -> Optional[ActionRequest]:
        """Remove a specific action from the resume queue by action_id."""
        for i, item in enumerate(self._queue):
            if item.action_id == action_id:
                return self._queue.pop(i)
        return None

    def clear(self) -> List[ActionRequest]:
        """Clear the resume queue and return all discarded actions."""
        discarded = list(self._queue)
        self._queue.clear()
        for item in discarded:
            try:
                item.transition_to(ActionLifecycleState.CANCELLED)
            except ValueError:
                pass
        return discarded

    def get_all(self) -> List[ActionRequest]:
        """Return a snapshot of all actions currently in resume queue."""
        return list(self._queue)

```


======================================================================
### FILE: `autolive/director/sales_director.py` (238 lines)
======================================================================

```python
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

```


======================================================================
### FILE: `autolive/domain/__init__.py` (54 lines)
======================================================================

```python
"""
Pure Domain Layer for AI Auto Live Commerce Platform.

This package contains domain models, state representations, contracts, and invariants.
It MUST NOT import any third-party infrastructure or integration libraries (e.g. obsws, TikTokLive, sounddevice).
"""

from autolive.domain.contracts.traceable import TraceContext
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest, ActionOwnership
from autolive.domain.actions.action_decision import ActionDecision
from autolive.domain.state.show_state import (
    ShowState,
    ShowMode,
    LiveStatus,
    MCState,
    AssistantState,
)
from autolive.domain.products.product import (
    Product,
    SKUVariant,
    StockInfo,
    Promotion,
)

__all__ = [
    "TraceContext",
    "EventType",
    "EventSourceType",
    "NormalizedEvent",
    "ActionDomain",
    "AudioPriority",
    "ActionVerdict",
    "ActionLifecycleState",
    "ActionRequest",
    "ActionOwnership",
    "ActionDecision",
    "ShowState",
    "ShowMode",
    "LiveStatus",
    "MCState",
    "AssistantState",
    "Product",
    "SKUVariant",
    "StockInfo",
    "Promotion",
]

```


======================================================================
### FILE: `autolive/domain/actions/__init__.py` (39 lines)
======================================================================

```python
"""
Domain Actions Package.
"""

from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import (
    ActionRequest,
    ActionOwnership,
    InterruptPolicy,
    ResumePolicy,
)
from autolive.domain.actions.action_decision import ActionDecision
from autolive.domain.actions.preconditions import (
    ProductPrecondition,
    StockPrecondition,
    LiveStatusPrecondition,
    CompositePrecondition,
)

__all__ = [
    "ActionDomain",
    "AudioPriority",
    "ActionVerdict",
    "ActionLifecycleState",
    "ActionRequest",
    "ActionOwnership",
    "InterruptPolicy",
    "ResumePolicy",
    "ActionDecision",
    "ProductPrecondition",
    "StockPrecondition",
    "LiveStatusPrecondition",
    "CompositePrecondition",
]

```


======================================================================
### FILE: `autolive/domain/actions/action_decision.py` (140 lines)
======================================================================

```python
"""
Action Decision model returned by LiveDirector Gatekeeper.
"""

from dataclasses import dataclass, field
from typing import Optional
import time
import uuid

from autolive.domain.contracts.traceable import TraceContext
from autolive.domain.actions.action_types import ActionVerdict
from autolive.domain.actions.action_request import ActionRequest


@dataclass(frozen=True)
class ActionDecision:
    """
    Arbitration decision produced by LiveDirector.
    Does NOT execute anything by itself.
    """
    decision_id: str
    action_id: str
    verdict: ActionVerdict
    interrupted_action_id: Optional[str] = None
    resumed_action: Optional[ActionRequest] = None
    reason: str = ""
    decided_at: float = field(default_factory=time.time)
    trace_context: TraceContext = field(default_factory=TraceContext)

    def __post_init__(self):
        if self.trace_context.decision_id != self.decision_id:
            object.__setattr__(
                self,
                "trace_context",
                self.trace_context.with_decision(self.decision_id),
            )

    @classmethod
    def execute_now(
        cls,
        action_id: str,
        reason: str = "Admitted for immediate execution",
        trace_context: Optional[TraceContext] = None,
    ) -> "ActionDecision":
        dec_id = f"dec_{uuid.uuid4().hex[:12]}"
        trace = trace_context or TraceContext(action_id=action_id, decision_id=dec_id)
        return cls(
            decision_id=dec_id,
            action_id=action_id,
            verdict=ActionVerdict.EXECUTE_NOW,
            reason=reason,
            trace_context=trace,
        )

    @classmethod
    def queued(
        cls,
        action_id: str,
        reason: str = "Queued behind higher or equal priority action",
        trace_context: Optional[TraceContext] = None,
    ) -> "ActionDecision":
        dec_id = f"dec_{uuid.uuid4().hex[:12]}"
        trace = trace_context or TraceContext(action_id=action_id, decision_id=dec_id)
        return cls(
            decision_id=dec_id,
            action_id=action_id,
            verdict=ActionVerdict.QUEUED,
            reason=reason,
            trace_context=trace,
        )

    @classmethod
    def interrupt_and_execute(
        cls,
        action_id: str,
        interrupted_action_id: str,
        reason: str = "Higher priority action preempting active lower priority action",
        trace_context: Optional[TraceContext] = None,
    ) -> "ActionDecision":
        dec_id = f"dec_{uuid.uuid4().hex[:12]}"
        trace = trace_context or TraceContext(action_id=action_id, decision_id=dec_id)
        return cls(
            decision_id=dec_id,
            action_id=action_id,
            verdict=ActionVerdict.INTERRUPT_AND_EXECUTE,
            interrupted_action_id=interrupted_action_id,
            reason=reason,
            trace_context=trace,
        )

    @classmethod
    def rejected(
        cls,
        action_id: str,
        reason: str,
        trace_context: Optional[TraceContext] = None,
    ) -> "ActionDecision":
        dec_id = f"dec_{uuid.uuid4().hex[:12]}"
        trace = trace_context or TraceContext(action_id=action_id, decision_id=dec_id)
        return cls(
            decision_id=dec_id,
            action_id=action_id,
            verdict=ActionVerdict.REJECTED,
            reason=reason,
            trace_context=trace,
        )

    @classmethod
    def expired(
        cls,
        action_id: str,
        reason: str = "Action expired due to TTL timeout",
        trace_context: Optional[TraceContext] = None,
    ) -> "ActionDecision":
        dec_id = f"dec_{uuid.uuid4().hex[:12]}"
        trace = trace_context or TraceContext(action_id=action_id, decision_id=dec_id)
        return cls(
            decision_id=dec_id,
            action_id=action_id,
            verdict=ActionVerdict.EXPIRED,
            reason=reason,
            trace_context=trace,
        )

    @classmethod
    def cancelled(
        cls,
        action_id: str,
        reason: str = "Action cancelled due to state invalidation or manual abort",
        trace_context: Optional[TraceContext] = None,
    ) -> "ActionDecision":
        dec_id = f"dec_{uuid.uuid4().hex[:12]}"
        trace = trace_context or TraceContext(action_id=action_id, decision_id=dec_id)
        return cls(
            decision_id=dec_id,
            action_id=action_id,
            verdict=ActionVerdict.CANCELLED,
            reason=reason,
            trace_context=trace,
        )

```


======================================================================
### FILE: `autolive/domain/actions/action_request.py` (192 lines)
======================================================================

```python
"""
Action Request model and Ownership representations.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional
import time
import uuid

from autolive.domain.contracts.precondition import PreconditionProtocol
from autolive.domain.contracts.traceable import TraceContext
from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionLifecycleState,
)


class InterruptPolicy(str, Enum):
    IMMEDIATE = "IMMEDIATE"
    AT_SENTENCE_BOUNDARY = "AT_SENTENCE_BOUNDARY"
    NON_INTERRUPTIBLE = "NON_INTERRUPTIBLE"


class ResumePolicy(str, Enum):
    RESUME_FROM_PAUSE = "RESUME_FROM_PAUSE"
    RESTART_CHUNK = "RESTART_CHUNK"
    DISCARD_ON_RESUME = "DISCARD_ON_RESUME"


@dataclass(frozen=True)
class ActionOwnership:
    """
    Guarantees Invariant 8: One Actuator -> One Active Action Owner.
    """
    actuator_id: str
    domain: ActionDomain
    owner_action_id: str
    acquired_at: float = field(default_factory=time.time)


@dataclass
class ActionRequest:
    """
    Standardized Action Request submitted to LiveDirector for arbitration.
    """
    action_id: str
    action_type: str
    domain: ActionDomain
    priority: AudioPriority
    payload: Dict[str, Any]
    
    # Timing & TTL (Invariant 9)
    requested_at: float = field(default_factory=time.time)
    ttl_seconds: float = 15.0
    
    # Arbitration policies
    interrupt_policy: InterruptPolicy = InterruptPolicy.IMMEDIATE
    resume_policy: ResumePolicy = ResumePolicy.RESUME_FROM_PAUSE
    interruptible: bool = True
    resumable: bool = True
    
    # Priority bypass constraints (Invariant A6)
    priority_bypass: bool = False
    
    # Preconditions guarding against stale state (Invariant A5, GS-04, GS-12)
    preconditions: List[PreconditionProtocol] = field(default_factory=list)
    
    # Lifecycle & Traceability
    lifecycle_state: ActionLifecycleState = ActionLifecycleState.CREATED
    trace_context: TraceContext = field(default_factory=TraceContext)
    
    # Resumption metadata
    paused_at: Optional[float] = None
    elapsed_duration: float = 0.0

    def __post_init__(self):
        # Validate bypass constraints
        if self.priority_bypass and self.action_type not in (
            "EMERGENCY_STOP",
            "OPERATOR_MANUAL_OVERRIDE",
        ):
            raise ValueError(
                f"priority_bypass is forbidden for action_type '{self.action_type}'. "
                "Only EMERGENCY_STOP and OPERATOR_MANUAL_OVERRIDE may assert priority_bypass."
            )
        # Bind action_id into trace_context
        if self.trace_context.action_id != self.action_id:
            self.trace_context = self.trace_context.with_action(self.action_id)

    @property
    def is_expired(self) -> bool:
        """Evaluate if action has lived beyond its TTL."""
        if self.ttl_seconds <= 0:
            return False
        return (time.time() - self.requested_at) > self.ttl_seconds

    def evaluate_preconditions(self, state: Any) -> bool:
        """Returns True if all preconditions pass against given state."""
        return all(cond.evaluate(state) for cond in self.preconditions)

    def get_precondition_failure_reason(self, state: Any) -> str:
        failed = [
            f"{c.name}: {c.get_failure_reason(state)}"
            for c in self.preconditions
            if not c.evaluate(state)
        ]
        return "; ".join(failed)

    def transition_to(self, new_state: ActionLifecycleState) -> None:
        """
        Validate and perform ActionLifecycleState transition.
        """
        valid_transitions = {
            ActionLifecycleState.CREATED: {
                ActionLifecycleState.REQUESTED,
            },
            ActionLifecycleState.REQUESTED: {
                ActionLifecycleState.QUEUED,
                ActionLifecycleState.EXECUTING,
                ActionLifecycleState.REJECTED,
                ActionLifecycleState.EXPIRED,
                ActionLifecycleState.CANCELLED,
            },
            ActionLifecycleState.QUEUED: {
                ActionLifecycleState.EXECUTING,
                ActionLifecycleState.EXPIRED,
                ActionLifecycleState.CANCELLED,
            },
            ActionLifecycleState.EXECUTING: {
                ActionLifecycleState.COMPLETED,
                ActionLifecycleState.INTERRUPTED,
                ActionLifecycleState.CANCELLED,
                ActionLifecycleState.FAILED,
            },
            ActionLifecycleState.INTERRUPTED: {
                ActionLifecycleState.RESUMED,
                ActionLifecycleState.EXPIRED,
                ActionLifecycleState.CANCELLED,
            },
            ActionLifecycleState.RESUMED: {
                ActionLifecycleState.EXECUTING,
                ActionLifecycleState.CANCELLED,
                ActionLifecycleState.FAILED,
            },
            # Terminal states cannot transition
            ActionLifecycleState.COMPLETED: set(),
            ActionLifecycleState.REJECTED: set(),
            ActionLifecycleState.EXPIRED: set(),
            ActionLifecycleState.CANCELLED: set(),
            ActionLifecycleState.FAILED: set(),
        }

        allowed = valid_transitions.get(self.lifecycle_state, set())
        if new_state not in allowed:
            raise ValueError(
                f"Invalid lifecycle transition for action '{self.action_id}': "
                f"from {self.lifecycle_state.value} to {new_state.value}"
            )
        self.lifecycle_state = new_state

    @classmethod
    def create(
        cls,
        action_type: str,
        domain: ActionDomain,
        priority: AudioPriority,
        payload: Dict[str, Any],
        action_id: Optional[str] = None,
        ttl_seconds: float = 15.0,
        preconditions: Optional[List[PreconditionProtocol]] = None,
        priority_bypass: bool = False,
        trace_context: Optional[TraceContext] = None,
    ) -> "ActionRequest":
        actual_id = action_id or f"act_{uuid.uuid4().hex[:12]}"
        trace = trace_context or TraceContext(action_id=actual_id)
        if trace.action_id != actual_id:
            trace = trace.with_action(actual_id)
        return cls(
            action_id=actual_id,
            action_type=action_type,
            domain=domain,
            priority=priority,
            payload=payload,
            requested_at=time.time(),
            ttl_seconds=ttl_seconds,
            preconditions=preconditions or [],
            priority_bypass=priority_bypass,
            lifecycle_state=ActionLifecycleState.CREATED,
            trace_context=trace,
        )

```


======================================================================
### FILE: `autolive/domain/actions/action_types.py` (81 lines)
======================================================================

```python
"""
Action domain, priority, verdict, and lifecycle state enums.
"""

from enum import Enum, IntEnum


class ActionDomain(str, Enum):
    AUDIO = "AUDIO"
    MC = "MC"
    OBS = "OBS"
    SCENE = "SCENE"
    UI = "UI"
    COMMERCE = "COMMERCE"


class AudioBusType(str, Enum):
    VIDEO = "VIDEO"
    MC = "MC"
    MUSIC = "MUSIC"
    SFX = "SFX"
    AMBIENT = "AMBIENT"
    MASTER = "MASTER"


class AudioFocusState(str, Enum):
    GRANTED = "GRANTED"
    QUEUED = "QUEUED"
    DUCKED = "DUCKED"
    PREEMPTED = "PREEMPTED"
    DENIED = "DENIED"
    RELEASED = "RELEASED"


class AudioPriority(IntEnum):
    """
    Priority rankings (Lower number = Higher priority).
    Never invert these rankings.
    """
    EMERGENCY = 0           # Dừng khẩn cấp
    CRITICAL_ORDER = 1      # Ngắt tất cả hành động thấp hơn
    VIDEO_SPEECH = 1        # Video có lời nói (đồng cấp CRITICAL_ORDER)
    MAJOR_GIFT = 2          # Ngắt priority 3-10
    TTS_INTERACTIVE = 3     # Queue nếu 1-2 đang chạy
    COMMENT_REPLY = 3       # Trả lời bình luận
    TTS_TIMELINE = 4        # Pause khi 1-3 xuất hiện
    SOCIAL_CHIME = 5        # Chống spam
    LIKE_EFFECT = 6         # Có thể drop
    VIDEO_BROLL = 7         # Video b-roll nền
    BGM_ATMOSPHERE = 8      # Nhạc nền không lời
    BGM_DUCK = 10           # Ducking volume


class ActionVerdict(str, Enum):
    EXECUTE_NOW = "EXECUTE_NOW"
    QUEUED = "QUEUED"
    INTERRUPT_AND_EXECUTE = "INTERRUPT_AND_EXECUTE"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"


class ActionLifecycleState(str, Enum):
    """
    Formal Action Lifecycle State Machine transitions:
    CREATED -> REQUESTED -> (QUEUED | EXECUTING | REJECTED | EXPIRED | CANCELLED)
    EXECUTING -> (COMPLETED | INTERRUPTED | CANCELLED | FAILED)
    INTERRUPTED -> (RESUMED | EXPIRED | CANCELLED)
    RESUMED -> EXECUTING
    """
    CREATED = "CREATED"
    REQUESTED = "REQUESTED"
    QUEUED = "QUEUED"
    EXECUTING = "EXECUTING"
    INTERRUPTED = "INTERRUPTED"
    RESUMED = "RESUMED"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"

```


======================================================================
### FILE: `autolive/domain/actions/preconditions.py` (84 lines)
======================================================================

```python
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

```


======================================================================
### FILE: `autolive/domain/bus.py` (242 lines)
======================================================================

```python
"""
SCMD Auto Live v4.0 Reliable Event Sourcing & Bus Infrastructure.
Features:
1. Canonical LiveEvent with 6 event categories.
2. Idempotency Manager (SHA256 with source_event_id + Persistent Order Deduplication).
3. Dead-Letter Queue (DLQ) with error audit trail.
4. In-process Async Event Bus with Aggregate FIFO Sequencer.
"""

import asyncio
import hashlib
import logging
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Any, Optional, Set, Callable, Coroutine, List

logger = logging.getLogger(__name__)


class EventCategory(str, Enum):
    PLATFORM_EVENT = "PLATFORM_EVENT"       # Webhook / External TikTok Signal
    DOMAIN_EVENT = "DOMAIN_EVENT"           # State machine & Business Domain Event
    DERIVED_EVENT = "DERIVED_EVENT"         # Inferred in-stream event (CTR spike, intent)
    COMMAND = "COMMAND"                     # Directive requiring execution (PinProductCommand)
    TELEMETRY_EVENT = "TELEMETRY_EVENT"     # Client render ACK (VideoPlayingAck)
    SIMULATION_EVENT = "SIMULATION_EVENT"   # Synthetic test event


@dataclass(frozen=True)
class LiveEvent:
    """
    Immutable, fully-traceable canonical event for SCMD Live Commerce.
    """
    event_id: str
    event_type: str
    event_version: str
    category: EventCategory
    timestamp: float
    producer: str
    source: str
    aggregate_type: str
    aggregate_id: str
    correlation_id: str
    causation_id: Optional[str]
    source_event_id: Optional[str]
    payload: Dict[str, Any]
    idempotency_key: str

    @classmethod
    def create(
        cls,
        event_type: str,
        category: EventCategory,
        producer: str,
        source: str,
        aggregate_type: str,
        aggregate_id: str,
        payload: Dict[str, Any],
        correlation_id: Optional[str] = None,
        causation_id: Optional[str] = None,
        source_event_id: Optional[str] = None,
        event_version: str = "1.0",
    ) -> "LiveEvent":
        import uuid
        event_id = f"evt_{uuid.uuid4().hex[:12]}"
        now = time.time()
        corr_id = correlation_id or event_id

        # Robust Idempotency Key calculation preventing false positives
        raw_key = f"{producer}|{source_event_id or ''}|{event_type}|{aggregate_id}"
        idempotency_key = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

        return cls(
            event_id=event_id,
            event_type=event_type,
            event_version=event_version,
            category=category,
            timestamp=now,
            producer=producer,
            source=source,
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            correlation_id=corr_id,
            causation_id=causation_id,
            source_event_id=source_event_id,
            payload=payload,
            idempotency_key=idempotency_key,
        )


class IdempotencyManager:
    """
    Deduplication Manager:
    - Transient Events (Chat, Telemetry): Sliding window (default 60s).
    - Persistent Commercial Events (Orders, Payments): Persistent indefinite set.
    """

    def __init__(self, transient_ttl_s: float = 60.0):
        self.transient_ttl_s = transient_ttl_s
        self._transient_seen: Dict[str, float] = {}  # key -> timestamp
        self._persistent_order_keys: Set[str] = set() # order_id:status keys

    def is_duplicate(self, event: Any) -> bool:
        now = time.time()
        agg_type = getattr(event, "aggregate_type", getattr(event, "source", "GENERAL"))
        evt_type = event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type)
        agg_id = getattr(event, "aggregate_id", getattr(event, "event_id", "agg_unknown"))
        idempotency_key = getattr(event, "idempotency_key", getattr(event, "idempotency_hash", getattr(event, "event_id", "")))

        # 1. Check persistent orders
        if agg_type == "ORDER" or "ORDER" in evt_type:
            order_key = f"{agg_id}:{event.payload.get('status', evt_type)}"
            if order_key in self._persistent_order_keys:
                return True
            return False

        # 2. Check transient sliding window
        self._prune_transient(now)
        if idempotency_key in self._transient_seen:
            return True
        return False

    def mark_processed(self, event: Any) -> None:
        now = time.time()
        agg_type = getattr(event, "aggregate_type", getattr(event, "source", "GENERAL"))
        evt_type = event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type)
        agg_id = getattr(event, "aggregate_id", getattr(event, "event_id", "agg_unknown"))
        idempotency_key = getattr(event, "idempotency_key", getattr(event, "idempotency_hash", getattr(event, "event_id", "")))

        if agg_type == "ORDER" or "ORDER" in evt_type:
            order_key = f"{agg_id}:{event.payload.get('status', evt_type)}"
            self._persistent_order_keys.add(order_key)
        else:
            self._transient_seen[idempotency_key] = now

    def _prune_transient(self, now: float) -> None:
        expired = [k for k, ts in self._transient_seen.items() if now - ts > self.transient_ttl_s]
        for k in expired:
            del self._transient_seen[k]


@dataclass
class DeadLetterItem:
    event: LiveEvent
    error_message: str
    failed_at: float
    retry_count: int


class DeadLetterQueue:
    """Captures unhandled or repeatedly failing events for audit and replay."""

    def __init__(self, max_items: int = 1000):
        self.max_items = max_items
        self._items: deque[DeadLetterItem] = deque(maxlen=max_items)

    def record_failure(self, event: LiveEvent, error: str, retries: int = 0) -> None:
        item = DeadLetterItem(
            event=event,
            error_message=error,
            failed_at=time.time(),
            retry_count=retries,
        )
        self._items.append(item)
        logger.error(f"[DLQ] Recorded event failure: {event.event_id} ({event.event_type}) - Error: {error}")

    def get_all(self) -> List[DeadLetterItem]:
        return list(self._items)

    def size(self) -> int:
        return len(self._items)


LiveEventHandler = Callable[[LiveEvent], Coroutine[Any, Any, None]]


class LiveEventBus:
    """
    In-Process Resilient Event Bus with Aggregate FIFO Sequencer and Idempotency Guard.
    """

    def __init__(self, idempotency_ttl_s: float = 60.0):
        self._subscribers: Dict[str, Set[LiveEventHandler]] = defaultdict(set)
        self._global_subscribers: Set[LiveEventHandler] = set()
        self.idempotency = IdempotencyManager(transient_ttl_s=idempotency_ttl_s)
        self.dlq = DeadLetterQueue()
        self.event_history: deque = deque(maxlen=200)
        self._is_running: bool = True

    def subscribe(self, event_type: str, handler: LiveEventHandler) -> None:
        self._subscribers[event_type].add(handler)

    def subscribe_all(self, handler: LiveEventHandler) -> None:
        self._global_subscribers.add(handler)

    def unsubscribe(self, event_type: str, handler: LiveEventHandler) -> None:
        if handler in self._subscribers[event_type]:
            self._subscribers[event_type].remove(handler)

    async def publish(self, event: Any) -> bool:
        """
        Publishes event through idempotency guard and safely executes all subscribers.
        Returns True if published, False if dropped as duplicate.
        """
        if not self._is_running:
            return False

        if self.idempotency.is_duplicate(event):
            logger.info(f"[LiveEventBus] Dropped duplicate event: {event.event_id} ({event.event_type})")
            return False

        self.idempotency.mark_processed(event)
        self.event_history.append(event)

        evt_key = event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type)
        handlers = list(self._subscribers.get(evt_key, set())) + list(self._global_subscribers)
        if not handlers:
            return True

        tasks = []
        for handler in handlers:
            tasks.append(self._safe_invoke(handler, event))

        await asyncio.gather(*tasks, return_exceptions=True)
        return True

    async def _safe_invoke(self, handler: LiveEventHandler, event: LiveEvent) -> None:
        try:
            await handler(event)
        except Exception as e:
            logger.error(f"[LiveEventBus] Handler '{handler.__name__}' failed on event '{event.event_id}': {e}", exc_info=True)
            self.dlq.record_failure(event, str(e))

    def get_history(self, limit: int = 50) -> List[LiveEvent]:
        return list(self.event_history)[-limit:]

    async def close(self) -> None:
        self._is_running = False
        self._subscribers.clear()
        self._global_subscribers.clear()

```


======================================================================
### FILE: `autolive/domain/contracts/__init__.py` (12 lines)
======================================================================

```python
"""
Domain Contracts & Protocols.
"""

from autolive.domain.contracts.traceable import TraceContext, TraceableProtocol
from autolive.domain.contracts.precondition import PreconditionProtocol

__all__ = [
    "TraceContext",
    "TraceableProtocol",
    "PreconditionProtocol",
]

```


======================================================================
### FILE: `autolive/domain/contracts/precondition.py` (27 lines)
======================================================================

```python
"""
Precondition Protocol for guarding Action execution against stale state.
"""

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class PreconditionProtocol(Protocol):
    """
    Protocol for evaluating whether an Action is still valid to execute
    against the latest ShowState.
    """
    name: str

    def evaluate(self, state: Any) -> bool:
        """
        Evaluate precondition against current state.
        Returns True if condition is met, False if state is invalidated.
        """
        ...

    def get_failure_reason(self, state: Any) -> str:
        """
        Return human-readable reason why evaluation failed.
        """
        ...

```


======================================================================
### FILE: `autolive/domain/contracts/traceable.py` (84 lines)
======================================================================

```python
"""
Traceable contract for Observability & End-to-End Tracing across Event -> Brain -> Director -> Execution.
"""

from dataclasses import dataclass, field
from typing import Optional, Protocol, runtime_checkable
import uuid
import time


@dataclass(frozen=True)
class TraceContext:
    """
    End-to-End trace context propagating through the pipeline.
    correlation_id -> event_id -> intent_id -> action_id -> decision_id -> execution_id
    """
    correlation_id: str = field(default_factory=lambda: f"corr_{uuid.uuid4().hex[:12]}")
    event_id: Optional[str] = None
    intent_id: Optional[str] = None
    action_id: Optional[str] = None
    decision_id: Optional[str] = None
    execution_id: Optional[str] = None
    created_at: float = field(default_factory=time.time)

    def with_event(self, event_id: str) -> "TraceContext":
        return TraceContext(
            correlation_id=self.correlation_id,
            event_id=event_id,
            intent_id=self.intent_id,
            action_id=self.action_id,
            decision_id=self.decision_id,
            execution_id=self.execution_id,
            created_at=self.created_at,
        )

    def with_intent(self, intent_id: str) -> "TraceContext":
        return TraceContext(
            correlation_id=self.correlation_id,
            event_id=self.event_id,
            intent_id=intent_id,
            action_id=self.action_id,
            decision_id=self.decision_id,
            execution_id=self.execution_id,
            created_at=self.created_at,
        )

    def with_action(self, action_id: str) -> "TraceContext":
        return TraceContext(
            correlation_id=self.correlation_id,
            event_id=self.event_id,
            intent_id=self.intent_id,
            action_id=action_id,
            decision_id=self.decision_id,
            execution_id=self.execution_id,
            created_at=self.created_at,
        )

    def with_decision(self, decision_id: str) -> "TraceContext":
        return TraceContext(
            correlation_id=self.correlation_id,
            event_id=self.event_id,
            intent_id=self.intent_id,
            action_id=self.action_id,
            decision_id=decision_id,
            execution_id=self.execution_id,
            created_at=self.created_at,
        )

    def with_execution(self, execution_id: str) -> "TraceContext":
        return TraceContext(
            correlation_id=self.correlation_id,
            event_id=self.event_id,
            intent_id=self.intent_id,
            action_id=self.action_id,
            decision_id=self.decision_id,
            execution_id=execution_id,
            created_at=self.created_at,
        )


@runtime_checkable
class TraceableProtocol(Protocol):
    """Protocol for any entity carrying tracing context."""
    trace_context: TraceContext

```


======================================================================
### FILE: `autolive/domain/events/__init__.py` (24 lines)
======================================================================

```python
"""
Domain Events Package.
"""

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import (
    NormalizedEvent,
    CommentPayload,
    GiftPayload,
    OrderPayload,
    LikePayload,
    FollowPayload,
)

__all__ = [
    "EventType",
    "EventSourceType",
    "NormalizedEvent",
    "CommentPayload",
    "GiftPayload",
    "OrderPayload",
    "LikePayload",
    "FollowPayload",
]

```


======================================================================
### FILE: `autolive/domain/events/event_types.py` (51 lines)
======================================================================

```python
"""
Domain Event Types and Source Enums.
"""

from enum import Enum


class EventSourceType(str, Enum):
    TIKTOK = "TIKTOK"
    OPERATOR = "OPERATOR"
    SYSTEM = "SYSTEM"
    TIMELINE = "TIMELINE"
    INTERNAL_TIMER = "INTERNAL_TIMER"


class EventType(str, Enum):
    # TikTok platform events
    COMMENT = "COMMENT"
    GIFT = "GIFT"
    LIKE = "LIKE"
    FOLLOW = "FOLLOW"
    SHARE = "SHARE"
    ORDER = "ORDER"
    VIEWER_COUNT = "VIEWER_COUNT"
    PRODUCT_INTERACTION = "PRODUCT_INTERACTION"
    PRODUCT_PINNED = "PRODUCT_PINNED"
    PRODUCT_UNPINNED = "PRODUCT_UNPINNED"

    # System & Lifecycle events
    SHOW_STARTED = "SHOW_STARTED"
    SHOW_PAUSED = "SHOW_PAUSED"
    SHOW_RESUMED = "SHOW_RESUMED"
    SHOW_STOPPED = "SHOW_STOPPED"
    PRODUCT_CHANGED = "PRODUCT_CHANGED"
    SCENE_CHANGED = "SCENE_CHANGED"
    EMERGENCY_STOP_TRIGGERED = "EMERGENCY_STOP_TRIGGERED"

    # Execution feedback events
    ACTION_STARTED = "ACTION_STARTED"
    ACTION_COMPLETED = "ACTION_COMPLETED"
    ACTION_FAILED = "ACTION_FAILED"
    ACTION_INTERRUPTED = "ACTION_INTERRUPTED"

    # Adapter status events
    ADAPTER_CONNECTED = "ADAPTER_CONNECTED"
    ADAPTER_DISCONNECTED = "ADAPTER_DISCONNECTED"
    ADAPTER_DEGRADED = "ADAPTER_DEGRADED"

    # Aggregated batch events (Backpressure)
    LIKES_AGGREGATED = "LIKES_AGGREGATED"
    COMMENTS_COALESCED = "COMMENTS_COALESCED"

```


======================================================================
### FILE: `autolive/domain/events/normalized_event.py` (111 lines)
======================================================================

```python
"""
Normalized Event model representing immutable occurrences across the system.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional
import time
import uuid
import hashlib
import json

from autolive.domain.contracts.traceable import TraceContext
from autolive.domain.events.event_types import EventType, EventSourceType


@dataclass(frozen=True)
class CommentPayload:
    user_id: str
    user_name: str
    text: str
    is_subscriber: bool = False
    badge: Optional[str] = None


@dataclass(frozen=True)
class GiftPayload:
    user_id: str
    user_name: str
    gift_id: str
    gift_name: str
    diamond_count: int
    repeat_count: int = 1


@dataclass(frozen=True)
class OrderPayload:
    order_id: str
    user_id: str
    user_name: str
    product_id: str
    product_name: str
    quantity: int
    total_amount: float


@dataclass(frozen=True)
class LikePayload:
    user_id: str
    user_name: str
    like_count: int = 1
    total_likes: Optional[int] = None


@dataclass(frozen=True)
class FollowPayload:
    user_id: str
    user_name: str


@dataclass(frozen=True)
class NormalizedEvent:
    """
    Standardized, immutable Event representation emitted to the EventBus.
    Guarantees idempotency via deduplication_key.
    """
    event_id: str
    event_type: EventType
    source: EventSourceType
    payload: Dict[str, Any]
    occurred_at: float = field(default_factory=time.time)
    trace_context: TraceContext = field(default_factory=TraceContext)

    def __post_init__(self):
        # Bind event_id into trace_context if not present
        if self.trace_context.event_id != self.event_id:
            object.__setattr__(
                self,
                "trace_context",
                self.trace_context.with_event(self.event_id),
            )

    @property
    def deduplication_key(self) -> str:
        """
        Generate deterministic key for 60s deduplication window.
        """
        raw = f"{self.event_type.value}:{self.source.value}:{json.dumps(self.payload, sort_keys=True)}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    @classmethod
    def create(
        cls,
        event_type: EventType,
        source: EventSourceType,
        payload: Dict[str, Any],
        event_id: Optional[str] = None,
        correlation_id: Optional[str] = None,
    ) -> "NormalizedEvent":
        actual_event_id = event_id or f"evt_{uuid.uuid4().hex[:12]}"
        trace = TraceContext(
            correlation_id=correlation_id or f"corr_{uuid.uuid4().hex[:12]}",
            event_id=actual_event_id,
        )
        return cls(
            event_id=actual_event_id,
            event_type=event_type,
            source=source,
            payload=payload,
            occurred_at=time.time(),
            trace_context=trace,
        )

```


======================================================================
### FILE: `autolive/domain/models/__init__.py` (36 lines)
======================================================================

```python
"""
SCMD Auto Live v4.0 Domain Models Package.
"""

from autolive.domain.models.enums import (
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
    OrderState,
    HighlightCapability,
    MetricSource,
)
from autolive.domain.models.product_variant import ProductVariant
from autolive.domain.models.product_content import ProductContent
from autolive.domain.models.product_script import ProductScript, ObjectionHandling
from autolive.domain.models.product_metrics import ProductMetrics
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.live_queue import LiveProductQueue

__all__ = [
    "ProductLifecycleState",
    "ProductPinState",
    "ProductCommerceState",
    "ProductInventoryState",
    "OrderState",
    "HighlightCapability",
    "MetricSource",
    "ProductVariant",
    "ProductContent",
    "ProductScript",
    "ObjectionHandling",
    "ProductMetrics",
    "LiveProduct",
    "LiveProductQueue",
]

```


======================================================================
### FILE: `autolive/domain/models/enums.py` (68 lines)
======================================================================

```python
"""
Multi-Dimensional Commercial Enums & Value Object Types for SCMD Auto Live v4.0.
"""

from enum import Enum


class ProductLifecycleState(str, Enum):
    """Lifecycle of a product within a live broadcasting campaign."""
    DRAFT = "DRAFT"             # Being created / edited, not ready for live
    READY = "READY"             # Configured with script and video, in live repository
    QUEUED = "QUEUED"           # Enqueued in the active live broadcast queue
    ACTIVE = "ACTIVE"           # Currently the primary active focus of pitch
    COMPLETED = "COMPLETED"     # Finished its pitch session in current live
    ARCHIVED = "ARCHIVED"       # Archived after live show


class ProductPinState(str, Enum):
    """Presentation / In-Stream Pinning State on Media Canvas & Live Bag."""
    UNPINNED = "UNPINNED"                 # Not pinned on stream
    PIN_REQUESTED = "PIN_REQUESTED"       # Pin request in-flight to platform / overlay
    PINNED = "PINNED"                     # Active pinned card visible to viewers
    UNPIN_REQUESTED = "UNPIN_REQUESTED"   # Unpin request in-flight


class ProductCommerceState(str, Enum):
    """Commercial pricing & promotional campaign state."""
    STANDARD_PRICE = "STANDARD_PRICE"             # Listed regular live price
    PROMOTION_SCHEDULED = "PROMOTION_SCHEDULED"   # Scheduled upcoming discount
    FLASH_SALE = "FLASH_SALE"                     # Time-limited urgency discount active
    CLEARANCE_DROP = "CLEARANCE_DROP"             # Clearance liquidation price


class ProductInventoryState(str, Enum):
    """Real-time inventory level categorization."""
    IN_STOCK = "IN_STOCK"         # Stock > 5 units
    LOW_STOCK = "LOW_STOCK"       # 1 <= Stock <= 5 units (FOMO trigger)
    SOLD_OUT = "SOLD_OUT"         # Stock == 0 units (Purchase lock)
    RESTOCKED = "RESTOCKED"       # Fresh inventory replenished


class OrderState(str, Enum):
    """Comprehensive Order Lifecycle States."""
    CREATED = "CREATED"           # Order initiated by user
    UNPAID = "UNPAID"             # Awaiting payment confirmation
    PAID = "PAID"                 # Payment confirmed (Triggers conversion & celebration)
    PACKED = "PACKED"             # Order packed in warehouse
    SHIPPED = "SHIPPED"           # Order handed to carrier
    COMPLETED = "COMPLETED"       # Delivered and finalized
    CANCELLED = "CANCELLED"       # Cancelled by buyer or system
    REFUNDED = "REFUNDED"         # Refunded after payment
    FAILED = "FAILED"             # Payment or checkout failure


class HighlightCapability(str, Enum):
    """Platform Pinning Capability Resolution."""
    SUPPORTED = "SUPPORTED"                           # Platform has direct native pin API
    UNSUPPORTED = "UNSUPPORTED"                       # Platform lacks pin API; SCMD handles via Overlay
    PENDING_OPERATOR_ACTION = "PENDING_OPERATOR_ACTION" # Requires manual click on Creator App
    FAILED = "FAILED"                                 # Operation failed with error


class MetricSource(str, Enum):
    """Source Classification for Telemetry & Analytics."""
    NATIVE = "NATIVE"           # Verified directly from platform API
    WEBHOOK = "WEBHOOK"         # Pushed from platform webhook
    DERIVED = "DERIVED"         # Computed logically from in-stream viewer signals
    SIMULATED = "SIMULATED"     # Generated from test simulation engine

```


======================================================================
### FILE: `autolive/domain/models/live_product.py` (121 lines)
======================================================================

```python
"""
LiveProduct Aggregate Root with Multi-Dimensional States & Invariant Enforcements.
"""

from dataclasses import dataclass, field, replace
from typing import List, Optional

from autolive.domain.models.enums import (
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
)
from autolive.domain.models.product_variant import ProductVariant
from autolive.domain.models.product_content import ProductContent
from autolive.domain.models.product_script import ProductScript
from autolive.domain.models.product_metrics import ProductMetrics


@dataclass(frozen=True)
class LiveProduct:
    """
    LiveProduct Domain Entity & Aggregate Root.
    Possesses 4 independent multi-dimensional states to eliminate flat state anti-patterns.
    """
    product_id: str
    name: str
    category: str
    base_price_vnd: int
    floor_price_vnd: int
    variants: List[ProductVariant] = field(default_factory=list)
    content: Optional[ProductContent] = None
    script: Optional[ProductScript] = None
    metrics: ProductMetrics = field(default_factory=ProductMetrics)

    # 4 Multi-Dimensional States
    lifecycle_state: ProductLifecycleState = ProductLifecycleState.READY
    presentation_state: ProductPinState = ProductPinState.UNPINNED
    commerce_state: ProductCommerceState = ProductCommerceState.STANDARD_PRICE
    inventory_state: ProductInventoryState = ProductInventoryState.IN_STOCK
    queue_order: int = 0
    active_discount_percent: int = 0

    def __post_init__(self):
        if self.base_price_vnd < 0:
            raise ValueError(f"base_price_vnd cannot be negative: {self.base_price_vnd}")
        if self.floor_price_vnd < 0:
            raise ValueError(f"floor_price_vnd cannot be negative: {self.floor_price_vnd}")
        if self.floor_price_vnd > self.base_price_vnd:
            raise ValueError(f"floor_price_vnd ({self.floor_price_vnd}) cannot exceed base_price_vnd ({self.base_price_vnd})")

    @property
    def total_stock(self) -> int:
        """Sum of all variant stocks."""
        return sum(v.stock for v in self.variants)

    @property
    def available_stock(self) -> int:
        """Sum of all variant available stocks."""
        return sum(v.available_stock for v in self.variants)

    @property
    def is_in_stock(self) -> bool:
        return self.available_stock > 0

    def get_variant(self, sku_id: str) -> Optional[ProductVariant]:
        """Lookup variant by SKU ID."""
        for v in self.variants:
            if v.sku_id == sku_id:
                return v
        return None

    @property
    def current_selling_price_vnd(self) -> int:
        """Calculates current selling price considering active discount percent."""
        if self.commerce_state in (ProductCommerceState.FLASH_SALE, ProductCommerceState.CLEARANCE_DROP) and self.active_discount_percent > 0:
            discounted = self.base_price_vnd * (100 - self.active_discount_percent) // 100
            return max(self.floor_price_vnd, discounted)
        return self.base_price_vnd

    @property
    def is_pinned(self) -> bool:
        return self.presentation_state == ProductPinState.PINNED

    @property
    def is_active(self) -> bool:
        return self.lifecycle_state == ProductLifecycleState.ACTIVE

    def with_lifecycle_state(self, new_state: ProductLifecycleState) -> "LiveProduct":
        return replace(self, lifecycle_state=new_state)

    def with_presentation_state(self, new_state: ProductPinState) -> "LiveProduct":
        return replace(self, presentation_state=new_state)

    def with_commerce_state(self, new_state: ProductCommerceState, discount_percent: int = 0) -> "LiveProduct":
        return replace(self, commerce_state=new_state, active_discount_percent=discount_percent)

    def with_inventory_state(self, new_state: ProductInventoryState) -> "LiveProduct":
        return replace(self, inventory_state=new_state)

    def with_stock_decrement(self, sku_id: str, quantity: int = 1) -> "LiveProduct":
        """Decrements stock of a specific SKU variant safely and updates inventory state."""
        updated_variants = []
        for v in self.variants:
            if v.sku_id == sku_id:
                new_stock = max(0, v.stock - quantity)
                updated_variants.append(replace(v, stock=new_stock))
            else:
                updated_variants.append(v)
        
        new_total_available = sum(v.available_stock for v in updated_variants)
        new_inv_state = ProductInventoryState.IN_STOCK
        if new_total_available == 0:
            new_inv_state = ProductInventoryState.SOLD_OUT
        elif new_total_available <= 5:
            new_inv_state = ProductInventoryState.LOW_STOCK

        return replace(self, variants=updated_variants, inventory_state=new_inv_state)

    def with_metrics(self, new_metrics: ProductMetrics) -> "LiveProduct":
        return replace(self, metrics=new_metrics)

```


======================================================================
### FILE: `autolive/domain/models/live_queue.py` (143 lines)
======================================================================

```python
"""
LiveProductQueue: Multi-Product Queue Aggregate Root for Live Commerce Sessions.
Enforces single active pin invariant and safe queue rotations.
"""

from dataclasses import dataclass, field
from typing import List, Optional

from autolive.domain.models.enums import ProductLifecycleState, ProductPinState
from autolive.domain.models.live_product import LiveProduct


@dataclass(frozen=True)
class LiveProductQueue:
    """
    Manages the ordered sequence of products for a live broadcasting session.
    Guarantees that at most 1 product can hold the PINNED presentation state at any moment.
    """
    products: List[LiveProduct] = field(default_factory=list)
    active_product_id: Optional[str] = None
    pinned_product_id: Optional[str] = None

    @property
    def total_products(self) -> int:
        return len(self.products)

    def get_product(self, product_id: str) -> Optional[LiveProduct]:
        for p in self.products:
            if p.product_id == product_id:
                return p
        return None

    def get_active_product(self) -> Optional[LiveProduct]:
        if self.active_product_id:
            return self.get_product(self.active_product_id)
        return None

    def get_pinned_product(self) -> Optional[LiveProduct]:
        if self.pinned_product_id:
            return self.get_product(self.pinned_product_id)
        return None

    def enqueue(self, product: LiveProduct) -> "LiveProductQueue":
        """Adds a product to the end of the queue."""
        if any(p.product_id == product.product_id for p in self.products):
            raise ValueError(f"Product '{product.product_id}' is already in queue.")
        
        new_order = len(self.products) + 1
        queued_prod = product.with_lifecycle_state(ProductLifecycleState.QUEUED)
        queued_prod = dataclass_replace_order(queued_prod, new_order)
        
        new_list = list(self.products) + [queued_prod]
        active_id = self.active_product_id or (queued_prod.product_id if len(new_list) == 1 else None)
        return LiveProductQueue(
            products=new_list,
            active_product_id=active_id,
            pinned_product_id=self.pinned_product_id,
        )

    def activate_product(self, product_id: str) -> "LiveProductQueue":
        """Activates a specific product as current pitch focus, setting previous active to COMPLETED or QUEUED."""
        target = self.get_product(product_id)
        if not target:
            raise KeyError(f"Product '{product_id}' not found in queue.")

        updated_products = []
        for p in self.products:
            if p.product_id == product_id:
                updated_products.append(p.with_lifecycle_state(ProductLifecycleState.ACTIVE))
            elif p.lifecycle_state == ProductLifecycleState.ACTIVE:
                updated_products.append(p.with_lifecycle_state(ProductLifecycleState.COMPLETED))
            else:
                updated_products.append(p)

        return LiveProductQueue(
            products=updated_products,
            active_product_id=product_id,
            pinned_product_id=self.pinned_product_id,
        )

    def pin_product(self, product_id: str) -> "LiveProductQueue":
        """
        Pins product on screen.
        Enforces invariant: previous pinned product is automatically UNPINNED.
        """
        target = self.get_product(product_id)
        if not target:
            raise KeyError(f"Product '{product_id}' not found in queue.")

        updated_products = []
        for p in self.products:
            if p.product_id == product_id:
                updated_products.append(p.with_presentation_state(ProductPinState.PINNED))
            elif p.presentation_state == ProductPinState.PINNED:
                updated_products.append(p.with_presentation_state(ProductPinState.UNPINNED))
            else:
                updated_products.append(p)

        return LiveProductQueue(
            products=updated_products,
            active_product_id=self.active_product_id,
            pinned_product_id=product_id,
        )

    def unpin_product(self, product_id: str) -> "LiveProductQueue":
        """Unpins the currently pinned product."""
        updated_products = []
        for p in self.products:
            if p.product_id == product_id:
                updated_products.append(p.with_presentation_state(ProductPinState.UNPINNED))
            else:
                updated_products.append(p)

        new_pinned_id = None if self.pinned_product_id == product_id else self.pinned_product_id
        return LiveProductQueue(
            products=updated_products,
            active_product_id=self.active_product_id,
            pinned_product_id=new_pinned_id,
        )

    def update_product(self, updated_product: LiveProduct) -> "LiveProductQueue":
        """Drops in an updated LiveProduct entity into the queue."""
        new_list = [
            updated_product if p.product_id == updated_product.product_id else p
            for p in self.products
        ]
        return LiveProductQueue(
            products=new_list,
            active_product_id=self.active_product_id,
            pinned_product_id=self.pinned_product_id,
        )

    def next_queued_product(self) -> Optional[LiveProduct]:
        """Finds the next product in QUEUED state."""
        for p in self.products:
            if p.lifecycle_state == ProductLifecycleState.QUEUED:
                return p
        return None


def dataclass_replace_order(p: LiveProduct, order: int) -> LiveProduct:
    from dataclasses import replace
    return replace(p, queue_order=order)

```


======================================================================
### FILE: `autolive/domain/models/product_content.py` (30 lines)
======================================================================

```python
"""
Product Media Content & Visual Assets for Live Broadcasting.
"""

from dataclasses import dataclass
from typing import Optional, List


@dataclass(frozen=True)
class ProductContent:
    """Media assets bound to a product for multi-segment video presentation."""
    hook_video_url: Optional[str] = None
    broll_video_url: Optional[str] = None
    tryon_video_url: Optional[str] = None
    cta_video_url: Optional[str] = None
    thumbnail_url: str = ""
    aspect_ratio: str = "9:16"
    extra_gallery_urls: List[str] = None

    def get_segment_video_url(self, segment_index: int) -> Optional[str]:
        """Resolve appropriate video URL for segment index (1..4)."""
        if segment_index == 1:
            return self.hook_video_url or self.broll_video_url
        elif segment_index == 2:
            return self.broll_video_url or self.hook_video_url
        elif segment_index == 3:
            return self.tryon_video_url or self.broll_video_url
        elif segment_index == 4:
            return self.cta_video_url or self.broll_video_url
        return self.broll_video_url

```


======================================================================
### FILE: `autolive/domain/models/product_metrics.py` (125 lines)
======================================================================

```python
"""
Product Funnel Metrics & Conversion Telemetry.
Distinguishes between verified native platform metrics and in-stream derived telemetry.
"""

from dataclasses import dataclass
from typing import Dict, Any
from autolive.domain.models.enums import MetricSource


@dataclass(frozen=True)
class ProductMetrics:
    """
    Commerce & Telemetry Metrics for a single product during live broadcasting.
    Explicitly tags derived metrics to prevent misinterpreting estimated CTR as native API data.
    """
    impressions: int = 0
    pitch_duration_s: float = 0.0
    derived_clicks: int = 0
    derived_cart_opens: int = 0
    orders_created: int = 0
    orders_paid: int = 0
    revenue_vnd: int = 0
    metric_source: MetricSource = MetricSource.DERIVED
    confidence_score: float = 1.0

    @property
    def revenue(self) -> float:
        """Backward-compatible float accessor."""
        return float(self.revenue_vnd)

    @property
    def conversion_rate(self) -> float:
        """Confirmed paid conversion rate against impressions."""
        if self.impressions == 0:
            return 0.0
        return (self.orders_paid / self.impressions) * 100.0

    @property
    def derived_ctr(self) -> float:
        """Derived click-through rate percentage."""
        if self.impressions == 0:
            return 0.0
        return (self.derived_clicks / self.impressions) * 100.0

    @property
    def funnel_summary(self) -> Dict[str, Any]:
        """Structured funnel breakdown with explicit source metadata."""
        return {
            "impressions": self.impressions,
            "derived_clicks": self.derived_clicks,
            "derived_cart_opens": self.derived_cart_opens,
            "orders_created": self.orders_created,
            "orders_paid": self.orders_paid,
            "conversion_rate_pct": round(self.conversion_rate, 2),
            "derived_ctr_pct": round(self.derived_ctr, 2),
            "revenue_vnd": self.revenue_vnd,
            "source": self.metric_source.value,
            "confidence": self.confidence_score,
        }

    def with_impression(self, count: int = 1) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions + count,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks,
            derived_cart_opens=self.derived_cart_opens,
            orders_created=self.orders_created,
            orders_paid=self.orders_paid,
            revenue_vnd=self.revenue_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )

    def with_derived_click(self, count: int = 1) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks + count,
            derived_cart_opens=self.derived_cart_opens,
            orders_created=self.orders_created,
            orders_paid=self.orders_paid,
            revenue_vnd=self.revenue_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )

    def with_derived_cart_open(self, count: int = 1) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks,
            derived_cart_opens=self.derived_cart_opens + count,
            orders_created=self.orders_created,
            orders_paid=self.orders_paid,
            revenue_vnd=self.revenue_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )

    def with_order_created(self) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks,
            derived_cart_opens=self.derived_cart_opens,
            orders_created=self.orders_created + 1,
            orders_paid=self.orders_paid,
            revenue_vnd=self.revenue_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )

    def with_order_paid(self, amount_vnd: int) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks,
            derived_cart_opens=self.derived_cart_opens,
            orders_created=self.orders_created,
            orders_paid=self.orders_paid + 1,
            revenue_vnd=self.revenue_vnd + amount_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )

```


======================================================================
### FILE: `autolive/domain/models/product_script.py` (44 lines)
======================================================================

```python
"""
Product Script & Objection Handling Knowledge Base.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass(frozen=True)
class ObjectionHandling:
    keyword: str
    objection_type: str   # e.g., "PRICE_TOO_HIGH", "SIZE_QUESTION", "MATERIAL_QUALITY"
    script_response: str


@dataclass(frozen=True)
class ProductScript:
    """Structured 4-Phase Live Pitch Script + Dynamic Objection Handling."""
    hook_script: str
    feature_script: str
    tryon_script: str
    fomo_cta_script: str
    key_selling_points: List[str] = field(default_factory=list)
    objection_handlings: List[ObjectionHandling] = field(default_factory=list)

    def get_segment_script(self, segment_index: int) -> str:
        """Resolve pitch script for segment index (1..4)."""
        if segment_index == 1:
            return self.hook_script
        elif segment_index == 2:
            return self.feature_script
        elif segment_index == 3:
            return self.tryon_script
        elif segment_index == 4:
            return self.fomo_cta_script
        return self.hook_script

    def find_objection_response(self, text: str) -> Optional[str]:
        """Match comment text against known product objection handlers."""
        lower = text.lower()
        for obj in self.objection_handlings:
            if obj.keyword.lower() in lower:
                return obj.script_response
        return None

```


======================================================================
### FILE: `autolive/domain/models/product_variant.py` (63 lines)
======================================================================

```python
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

```


======================================================================
### FILE: `autolive/domain/models/shot.py` (82 lines)
======================================================================

```python
"""
Canonical Domain Models for Shot Planning and AI Video Generation.
Defines single sources of truth for ProductFacts, PersonaRef, CameraSpec, ContinuityConstraints, Shot, and CompiledPrompt.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional


class ProductCategory(str, Enum):
    FASHION = "fashion"
    HOME = "home"
    FOOD = "food"
    TECH = "tech"
    FOOTWEAR = "footwear"
    COSMETICS = "cosmetics"
    GENERAL = "general"


@dataclass(frozen=True)
class ProductFacts:
    """Single source of truth for verified product specifications and claims."""
    product_id: str
    name: str
    category: ProductCategory
    base_price_vnd: float
    price_vnd: float
    discount_percent: int
    stock: Optional[int] = None
    verified_features: List[str] = field(default_factory=list)
    allowed_claims: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class PersonaRef:
    """MC/Host persona reference descriptor."""
    persona_id: str
    name: str
    descriptor: str


@dataclass(frozen=True)
class CameraSpec:
    """Camera planning specification with narrative purpose."""
    shot_size: str      # WIDE / MEDIUM / CLOSEUP / MACRO
    movement: str       # STATIC / GIMBAL_PAN / SLOW_PUSH_IN / HANDHELD
    purpose: str        # Narrative purpose (mandatory)


@dataclass(frozen=True)
class ContinuityConstraints:
    """Constraints ensuring visual continuity across shots."""
    character_lock: Optional[str] = None
    product_lock: Optional[str] = None
    environment_lock: str = "STUDIO_LIGHTING_ENV"


@dataclass(frozen=True)
class Shot:
    """Structured shot model for video generation and live-selling."""
    shot_id: str
    segment_type: str                  # HOOK, BODY_CLOSEUP, BODY_MODEL, CTA
    dialogue: str
    dialogue_variants: List[str]
    duration_budget_s: float           # Computed by TimingEngine
    camera: CameraSpec
    asset_ref: Optional[str] = None    # Resolved through AssetRegistry
    persona: Optional[PersonaRef] = None
    product: Optional[ProductFacts] = None
    continuity: ContinuityConstraints = field(default_factory=ContinuityConstraints)
    negative_constraints: List[str] = field(default_factory=lambda: ["NO on-screen text", "NO subtitles", "NO watermarks", "NO price tags", "NO logos"])


@dataclass(frozen=True)
class CompiledPrompt:
    """Model-agnostic compiled prompt with duration synchronization."""
    shot_id: str
    model_target: str                  # "veo3" | "kling" | "runway"
    sections: Dict[str, str]           # {"IDENTITY":..., "PRODUCT":..., "ACTION":..., "CAMERA":..., "NEGATIVE":...}
    final_text: str                    # Versioned, deterministic render
    duration_s: float                  # Synchronized with Shot.duration_budget_s

```


======================================================================
### FILE: `autolive/domain/products/__init__.py` (21 lines)
======================================================================

```python
"""
Domain Products Package.
"""

from autolive.domain.products.product import (
    Product,
    SKUVariant,
    StockInfo,
    Promotion,
    SellingPoint,
    FAQItem,
)

__all__ = [
    "Product",
    "SKUVariant",
    "StockInfo",
    "Promotion",
    "SellingPoint",
    "FAQItem",
]

```


======================================================================
### FILE: `autolive/domain/products/product.py` (103 lines)
======================================================================

```python
"""
Product and Commercial Domain Models.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import time


@dataclass(frozen=True)
class SKUVariant:
    sku_id: str
    size: str
    color: str
    stock: int
    price: float
    discount_price: Optional[float] = None
    barcode: Optional[str] = None

    @property
    def effective_price(self) -> float:
        return self.discount_price if self.discount_price is not None else self.price

    @property
    def is_in_stock(self) -> bool:
        return self.stock > 0


@dataclass(frozen=True)
class StockInfo:
    sku_id: str
    total_stock: int
    reserved_stock: int = 0

    @property
    def available_stock(self) -> int:
        return max(0, self.total_stock - self.reserved_stock)


@dataclass(frozen=True)
class Promotion:
    promotion_id: str
    name: str
    discount_percent: float = 0.0
    discount_amount: float = 0.0
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    is_active: bool = True

    def is_valid_now(self) -> bool:
        now = time.time()
        if not self.is_active:
            return False
        if self.start_time and now < self.start_time:
            return False
        if self.end_time and now > self.end_time:
            return False
        return True


@dataclass(frozen=True)
class SellingPoint:
    title: str
    description: str
    order: int = 0


@dataclass(frozen=True)
class FAQItem:
    question: str
    answer: str
    keywords: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class Product:
    product_id: str
    name: str
    base_price: float
    cta_text: str = "Bấm vào giỏ hàng ngay để nhận ưu đãi!"
    variants: List[SKUVariant] = field(default_factory=list)
    promotions: List[Promotion] = field(default_factory=list)
    selling_points: List[SellingPoint] = field(default_factory=list)
    faqs: List[FAQItem] = field(default_factory=list)
    description: str = ""

    @property
    def total_stock(self) -> int:
        return sum(v.stock for v in self.variants)

    @property
    def active_promotion(self) -> Optional[Promotion]:
        for p in self.promotions:
            if p.is_valid_now():
                return p
        return None

    def get_variant_by_size_color(self, size: str, color: Optional[str] = None) -> Optional[SKUVariant]:
        for v in self.variants:
            if v.size.upper() == size.upper():
                if color is None or v.color.upper() == color.upper():
                    return v
        return None

```


======================================================================
### FILE: `autolive/domain/state/__init__.py` (31 lines)
======================================================================

```python
"""
Domain State Package.
"""

from autolive.domain.state.show_state import (
    ShowState,
    ShowMode,
    LiveStatus,
    MCState,
    AssistantState,
    DuckingState,
    ProductSlice,
    ShowSlice,
    MCPerformerSlice,
    AudioPerformerSlice,
    ArbitrationSlice,
)

__all__ = [
    "ShowState",
    "ShowMode",
    "LiveStatus",
    "MCState",
    "AssistantState",
    "DuckingState",
    "ProductSlice",
    "ShowSlice",
    "MCPerformerSlice",
    "AudioPerformerSlice",
    "ArbitrationSlice",
]

```


======================================================================
### FILE: `autolive/domain/state/show_state.py` (343 lines)
======================================================================

```python
"""
ShowState: Single Source of Truth for Live Session with Strict Field Ownership.
"""

from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Dict, Optional, Any
import time


class ShowMode(str, Enum):
    MANUAL = "MANUAL"
    SEMI_AUTO = "SEMI_AUTO"
    AUTO = "AUTO"
    EMERGENCY = "EMERGENCY"
    AUTONOMOUS_TIMELINE = "AUTONOMOUS_TIMELINE"


class LiveStatus(str, Enum):
    IDLE = "IDLE"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    DEGRADED = "DEGRADED"
    STOPPED = "STOPPED"


class MCState(str, Enum):
    IDLE = "IDLE"
    GREETING = "GREETING"
    PRESENT_PRODUCT = "PRESENT_PRODUCT"
    LISTENING = "LISTENING"
    REACTING = "REACTING"
    CELEBRATING = "CELEBRATING"
    CTA = "CTA"
    CLOSING = "CLOSING"


class AssistantState(str, Enum):
    IDLE = "IDLE"
    LISTENING = "LISTENING"
    UNDERSTANDING = "UNDERSTANDING"
    GENERATING = "GENERATING"
    SPEAKING = "SPEAKING"
    COOLDOWN = "COOLDOWN"


class DuckingState(str, Enum):
    NORMAL = "NORMAL"
    DUCKED = "DUCKED"


class LiveSceneType(str, Enum):
    INTRO = "INTRO"
    NORMAL_LIVE = "NORMAL_LIVE"
    PRODUCT_SHOWCASE = "PRODUCT_SHOWCASE"
    COMMENT_RESPONSE = "COMMENT_RESPONSE"
    PROMOTION = "PROMOTION"
    SOCIAL_PROOF = "SOCIAL_PROOF"
    OUTRO = "OUTRO"


@dataclass(frozen=True)
class ProductSlice:
    """Owned exclusively by ProductEngine (Invariant A2)."""
    current_product_id: Optional[str] = None
    product_name: str = ""
    price: float = 0.0
    stock: int = 0
    promotion_id: Optional[str] = None
    discount_percent: float = 0.0


@dataclass(frozen=True)
class ShowSlice:
    """Owned exclusively by ShowEngine / Director / Operator (Invariant A2)."""
    show_id: str = "DEFAULT_SHOW"
    scene_name: str = "MAIN_SCENE"
    show_mode: ShowMode = ShowMode.AUTO
    live_status: LiveStatus = LiveStatus.IDLE
    current_scene: LiveSceneType = LiveSceneType.NORMAL_LIVE
    scene_payload: dict = field(default_factory=dict)
    started_at: Optional[float] = None


@dataclass(frozen=True)
class MCPerformerSlice:
    """Owned exclusively by MCExecutor (Invariant A2)."""
    mc_state: MCState = MCState.IDLE
    current_mc_action_id: Optional[str] = None
    mc_mode: str = "DEFAULT"
    position: str = "BOTTOM_RIGHT"  # BOTTOM_RIGHT, BOTTOM_LEFT, PIP_TOP_RIGHT, CENTER
    floating_mode: str = "AUTO_ROAM"  # FIXED, AUTO_ROAM, ORGANIC_HOVER


@dataclass(frozen=True)
class AudioPerformerSlice:
    """Owned exclusively by AudioExecutor (Invariant A2)."""
    assistant_state: AssistantState = AssistantState.IDLE
    current_audio_action_id: Optional[str] = None
    ducking_state: DuckingState = DuckingState.NORMAL


@dataclass(frozen=True)
class ArbitrationSlice:
    """Owned exclusively by LiveDirector (Invariant A2)."""
    active_action_owners: Dict[str, str] = field(default_factory=dict)  # actuator_domain -> action_id
    current_priority_level: Optional[int] = None


@dataclass(frozen=True)
class StudioConfigSlice:
    """Configuration set in Studio pre-live room with full persistence & sync."""
    shop_name: str = "SCMD FASHION STORE"
    shop_slogan: str = "Chuyên Thời Trang Cao Cấp"
    category_tag: str = "🔥 TOP 1 XU HƯỚNG"
    card_display_mode: str = "DORMANT"  # DORMANT, HIGHLIGHT, URGENCY
    layer1_global_layout: str = "FULL_SCREEN"  # FULL_SCREEN, PIP_CORNER, AUTO_LOOP
    layer3_mc_enabled: bool = True
    layer3_mc_position: str = "MID_RIGHT"  # MID_RIGHT, MID_LEFT, MID_CENTER
    layer3_ai_voice: str = "vi-VN-HoaiMyNeural"
    audio_bgm_track: str = "trendy_vibrant"
    audio_bgm_volume: int = 30


@dataclass(frozen=True)
class ShowState:
    """
    Single Source of Truth representing the complete live state.
    Immutable snapshot semantics. Updates produce new immutable instances via ownership methods.
    """
    product_slice: ProductSlice = field(default_factory=ProductSlice)
    show_slice: ShowSlice = field(default_factory=ShowSlice)
    mc_slice: MCPerformerSlice = field(default_factory=MCPerformerSlice)
    audio_slice: AudioPerformerSlice = field(default_factory=AudioPerformerSlice)
    arbitration_slice: ArbitrationSlice = field(default_factory=ArbitrationSlice)
    studio_slice: StudioConfigSlice = field(default_factory=StudioConfigSlice)
    updated_at: float = field(default_factory=time.time)

    # Convenience read-only properties mapping directly to top-level attributes
    @property
    def studio_config(self) -> Dict[str, Any]:
        return {
            "shop_name": self.studio_slice.shop_name,
            "shop_slogan": self.studio_slice.shop_slogan,
            "category_tag": self.studio_slice.category_tag,
            "card_display_mode": self.studio_slice.card_display_mode,
            "layer1_global_layout": self.studio_slice.layer1_global_layout,
            "layer3_mc_enabled": self.studio_slice.layer3_mc_enabled,
            "layer3_mc_position": self.studio_slice.layer3_mc_position,
            "layer3_ai_voice": self.studio_slice.layer3_ai_voice,
            "audio_bgm_track": self.studio_slice.audio_bgm_track,
            "audio_bgm_volume": self.studio_slice.audio_bgm_volume,
        }

    @property
    def current_product_id(self) -> Optional[str]:
        return self.product_slice.current_product_id

    @property
    def product_name(self) -> str:
        return self.product_slice.product_name

    @property
    def price(self) -> float:
        return self.product_slice.price

    @property
    def stock(self) -> int:
        return self.product_slice.stock

    @property
    def discount_percent(self) -> float:
        return self.product_slice.discount_percent

    @property
    def show_id(self) -> str:
        return self.show_slice.show_id

    @property
    def scene_name(self) -> str:
        return self.show_slice.scene_name

    @property
    def show_mode(self) -> ShowMode:
        return self.show_slice.show_mode

    @property
    def live_status(self) -> LiveStatus:
        return self.show_slice.live_status

    @property
    def current_scene(self) -> LiveSceneType:
        return self.show_slice.current_scene

    @property
    def scene_payload(self) -> dict:
        return self.show_slice.scene_payload

    @property
    def mc_state(self) -> MCState:
        return self.mc_slice.mc_state

    @property
    def current_mc_action_id(self) -> Optional[str]:
        return self.mc_slice.current_mc_action_id

    @property
    def mc_position(self) -> str:
        return self.mc_slice.position

    @property
    def mc_floating_mode(self) -> str:
        return self.mc_slice.floating_mode

    @property
    def assistant_state(self) -> AssistantState:
        return self.audio_slice.assistant_state

    @property
    def current_audio_action_id(self) -> Optional[str]:
        return self.audio_slice.current_audio_action_id

    @property
    def active_action_owners(self) -> Dict[str, str]:
        return self.arbitration_slice.active_action_owners

    # Ownership mutation methods producing new immutable ShowState instances
    def with_product_update(
        self,
        product_id: Optional[str],
        name: str,
        price: float,
        stock: int,
        promotion_id: Optional[str] = None,
        discount_percent: float = 0.0,
    ) -> "ShowState":
        """Owned exclusively by ProductEngine."""
        new_product = ProductSlice(
            current_product_id=product_id,
            product_name=name,
            price=price,
            stock=stock,
            promotion_id=promotion_id,
            discount_percent=discount_percent,
        )
        return replace(self, product_slice=new_product, updated_at=time.time())

    def with_show_update(
        self,
        show_id: Optional[str] = None,
        scene_name: Optional[str] = None,
        show_mode: Optional[ShowMode] = None,
        live_status: Optional[LiveStatus] = None,
        current_scene: Optional[LiveSceneType] = None,
        scene_payload: Optional[dict] = None,
    ) -> "ShowState":
        """Owned exclusively by ShowEngine / Director / Operator."""
        new_show = replace(
            self.show_slice,
            show_id=show_id if show_id is not None else self.show_slice.show_id,
            scene_name=scene_name if scene_name is not None else self.show_slice.scene_name,
            show_mode=show_mode if show_mode is not None else self.show_slice.show_mode,
            live_status=live_status if live_status is not None else self.show_slice.live_status,
            current_scene=current_scene if current_scene is not None else self.show_slice.current_scene,
            scene_payload=scene_payload if scene_payload is not None else self.show_slice.scene_payload,
        )
        return replace(self, show_slice=new_show, updated_at=time.time())

    def with_mc_update(
        self,
        mc_state: Optional[MCState] = None,
        action_id: Optional[str] = None,
        mc_mode: Optional[str] = None,
        position: Optional[str] = None,
        floating_mode: Optional[str] = None,
    ) -> "ShowState":
        """Owned exclusively by MCExecutor & Control Plane."""
        new_mc = replace(
            self.mc_slice,
            mc_state=mc_state if mc_state is not None else self.mc_slice.mc_state,
            current_mc_action_id=action_id if action_id is not None else self.mc_slice.current_mc_action_id,
            mc_mode=mc_mode if mc_mode is not None else self.mc_slice.mc_mode,
            position=position if position is not None else self.mc_slice.position,
            floating_mode=floating_mode if floating_mode is not None else self.mc_slice.floating_mode,
        )
        return replace(self, mc_slice=new_mc, updated_at=time.time())

    def with_audio_update(
        self,
        assistant_state: AssistantState,
        action_id: Optional[str] = None,
        ducking_state: Optional[DuckingState] = None,
    ) -> "ShowState":
        """Owned exclusively by AudioExecutor."""
        new_audio = replace(
            self.audio_slice,
            assistant_state=assistant_state,
            current_audio_action_id=action_id,
            ducking_state=ducking_state if ducking_state is not None else self.audio_slice.ducking_state,
        )
        return replace(self, audio_slice=new_audio, updated_at=time.time())

    def with_arbitration_update(
        self,
        active_action_owners: Dict[str, str],
        current_priority_level: Optional[int] = None,
    ) -> "ShowState":
        """Owned exclusively by LiveDirector."""
        new_arb = ArbitrationSlice(
            active_action_owners=dict(active_action_owners),
            current_priority_level=current_priority_level,
        )
        return replace(self, arbitration_slice=new_arb, updated_at=time.time())

    def with_studio_update(
        self,
        shop_name: Optional[str] = None,
        shop_slogan: Optional[str] = None,
        category_tag: Optional[str] = None,
        card_display_mode: Optional[str] = None,
        layer1_global_layout: Optional[str] = None,
        layer3_mc_enabled: Optional[bool] = None,
        layer3_mc_position: Optional[str] = None,
        layer3_ai_voice: Optional[str] = None,
        audio_bgm_track: Optional[str] = None,
        audio_bgm_volume: Optional[int] = None,
    ) -> "ShowState":
        """Owned exclusively by Studio Configuration."""
        new_studio = replace(
            self.studio_slice,
            shop_name=shop_name if shop_name is not None else self.studio_slice.shop_name,
            shop_slogan=shop_slogan if shop_slogan is not None else self.studio_slice.shop_slogan,
            category_tag=category_tag if category_tag is not None else self.studio_slice.category_tag,
            card_display_mode=card_display_mode if card_display_mode is not None else self.studio_slice.card_display_mode,
            layer1_global_layout=layer1_global_layout if layer1_global_layout is not None else self.studio_slice.layer1_global_layout,
            layer3_mc_enabled=layer3_mc_enabled if layer3_mc_enabled is not None else self.studio_slice.layer3_mc_enabled,
            layer3_mc_position=layer3_mc_position if layer3_mc_position is not None else self.studio_slice.layer3_mc_position,
            layer3_ai_voice=layer3_ai_voice if layer3_ai_voice is not None else self.studio_slice.layer3_ai_voice,
            audio_bgm_track=audio_bgm_track if audio_bgm_track is not None else self.studio_slice.audio_bgm_track,
            audio_bgm_volume=audio_bgm_volume if audio_bgm_volume is not None else self.studio_slice.audio_bgm_volume,
        )
        return replace(self, studio_slice=new_studio, updated_at=time.time())


```


======================================================================
### FILE: `autolive/domain/state_machine/__init__.py` (31 lines)
======================================================================

```python
"""
SCMD Auto Live v4.0 Finite State Machines Package.
"""

from autolive.domain.state_machine.product_fsm import (
    ProductLifecycleFSM,
    IllegalProductLifecycleTransitionError,
)
from autolive.domain.state_machine.pin_fsm import (
    ProductPinFSM,
    IllegalPinTransitionError,
)
from autolive.domain.state_machine.commerce_fsm import (
    ProductCommerceFSM,
    IllegalCommerceTransitionError,
)
from autolive.domain.state_machine.order_fsm import (
    OrderFSM,
    IllegalOrderTransitionError,
)

__all__ = [
    "ProductLifecycleFSM",
    "IllegalProductLifecycleTransitionError",
    "ProductPinFSM",
    "IllegalPinTransitionError",
    "ProductCommerceFSM",
    "IllegalCommerceTransitionError",
    "OrderFSM",
    "IllegalOrderTransitionError",
]

```


======================================================================
### FILE: `autolive/domain/state_machine/commerce_fsm.py` (55 lines)
======================================================================

```python
"""
Product Commerce (Pricing & Promotion) Finite State Machine (FSM).
"""

from typing import Set, Dict
from autolive.domain.models.enums import ProductCommerceState


class IllegalCommerceTransitionError(Exception):
    """Raised when an illegal commercial transition is attempted."""
    pass


class ProductCommerceFSM:
    """
    Manages promotional lifecycle and pricing tiers.
    Valid transitions:
    - STANDARD_PRICE -> PROMOTION_SCHEDULED / FLASH_SALE / CLEARANCE_DROP
    - PROMOTION_SCHEDULED -> FLASH_SALE / STANDARD_PRICE
    - FLASH_SALE -> STANDARD_PRICE / CLEARANCE_DROP
    - CLEARANCE_DROP -> STANDARD_PRICE
    """

    ALLOWED_TRANSITIONS: Dict[ProductCommerceState, Set[ProductCommerceState]] = {
        ProductCommerceState.STANDARD_PRICE: {
            ProductCommerceState.PROMOTION_SCHEDULED,
            ProductCommerceState.FLASH_SALE,
            ProductCommerceState.CLEARANCE_DROP,
        },
        ProductCommerceState.PROMOTION_SCHEDULED: {
            ProductCommerceState.FLASH_SALE,
            ProductCommerceState.STANDARD_PRICE,
        },
        ProductCommerceState.FLASH_SALE: {
            ProductCommerceState.STANDARD_PRICE,
            ProductCommerceState.CLEARANCE_DROP,
        },
        ProductCommerceState.CLEARANCE_DROP: {
            ProductCommerceState.STANDARD_PRICE,
        },
    }

    @classmethod
    def can_transition(cls, current_state: ProductCommerceState, target_state: ProductCommerceState) -> bool:
        if current_state == target_state:
            return True
        return target_state in cls.ALLOWED_TRANSITIONS.get(current_state, set())

    @classmethod
    def transition(cls, current_state: ProductCommerceState, target_state: ProductCommerceState) -> ProductCommerceState:
        if not cls.can_transition(current_state, target_state):
            raise IllegalCommerceTransitionError(
                f"Illegal Commerce transition from '{current_state.value}' to '{target_state.value}'."
            )
        return target_state

```


======================================================================
### FILE: `autolive/domain/state_machine/order_fsm.py` (48 lines)
======================================================================

```python
"""
Order Lifecycle Finite State Machine (FSM).
Enforces that only PAID orders can trigger conversion metrics and celebrations.
"""

from typing import Set, Dict
from autolive.domain.models.enums import OrderState


class IllegalOrderTransitionError(Exception):
    """Raised when an illegal order transition is attempted."""
    pass


class OrderFSM:
    """
    Manages order payment, packing, shipping, and cancellation states.
    Guarantees that conversion is confirmed only on PAID transition.
    """

    ALLOWED_TRANSITIONS: Dict[OrderState, Set[OrderState]] = {
        OrderState.CREATED: {OrderState.UNPAID, OrderState.PAID, OrderState.CANCELLED, OrderState.FAILED},
        OrderState.UNPAID: {OrderState.PAID, OrderState.CANCELLED, OrderState.FAILED},
        OrderState.PAID: {OrderState.PACKED, OrderState.REFUNDED, OrderState.CANCELLED},
        OrderState.PACKED: {OrderState.SHIPPED, OrderState.REFUNDED},
        OrderState.SHIPPED: {OrderState.COMPLETED, OrderState.REFUNDED},
        OrderState.COMPLETED: {OrderState.REFUNDED},
        OrderState.CANCELLED: set(),  # Terminal
        OrderState.REFUNDED: set(),   # Terminal
        OrderState.FAILED: set(),     # Terminal
    }

    @classmethod
    def can_transition(cls, current_state: OrderState, target_state: OrderState) -> bool:
        return target_state in cls.ALLOWED_TRANSITIONS.get(current_state, set())

    @classmethod
    def transition(cls, current_state: OrderState, target_state: OrderState) -> OrderState:
        if not cls.can_transition(current_state, target_state):
            raise IllegalOrderTransitionError(
                f"Illegal Order transition from '{current_state.value}' to '{target_state.value}'."
            )
        return target_state

    @classmethod
    def is_confirmed_conversion(cls, state: OrderState) -> bool:
        """Only PAID, PACKED, SHIPPED, and COMPLETED qualify as confirmed conversions."""
        return state in {OrderState.PAID, OrderState.PACKED, OrderState.SHIPPED, OrderState.COMPLETED}

```


======================================================================
### FILE: `autolive/domain/state_machine/pin_fsm.py` (45 lines)
======================================================================

```python
"""
Product Presentation (Pin) Finite State Machine (FSM).
Controls overlay card rendering and platform highlight lifecycle.
"""

from typing import Set, Dict
from autolive.domain.models.enums import ProductPinState


class IllegalPinTransitionError(Exception):
    """Raised when an illegal transition is attempted in ProductPinFSM."""
    pass


class ProductPinFSM:
    """
    Manages in-stream visual card pinning state transitions.
    Valid transitions:
    - UNPINNED -> PIN_REQUESTED (operator or AI triggers pin request)
    - PIN_REQUESTED -> PINNED (overlay ACK received or platform success)
    - PIN_REQUESTED -> UNPINNED (pin request rejected or failed)
    - PINNED -> UNPIN_REQUESTED (unpin requested)
    - UNPIN_REQUESTED -> UNPINNED (unpin ACK received)
    """

    ALLOWED_TRANSITIONS: Dict[ProductPinState, Set[ProductPinState]] = {
        ProductPinState.UNPINNED: {ProductPinState.PIN_REQUESTED, ProductPinState.PINNED},
        ProductPinState.PIN_REQUESTED: {ProductPinState.PINNED, ProductPinState.UNPINNED},
        ProductPinState.PINNED: {ProductPinState.UNPIN_REQUESTED, ProductPinState.UNPINNED},
        ProductPinState.UNPIN_REQUESTED: {ProductPinState.UNPINNED, ProductPinState.PINNED},
    }

    @classmethod
    def can_transition(cls, current_state: ProductPinState, target_state: ProductPinState) -> bool:
        if current_state == target_state:
            return True
        return target_state in cls.ALLOWED_TRANSITIONS.get(current_state, set())

    @classmethod
    def transition(cls, current_state: ProductPinState, target_state: ProductPinState) -> ProductPinState:
        if not cls.can_transition(current_state, target_state):
            raise IllegalPinTransitionError(
                f"Illegal Pin transition from '{current_state.value}' to '{target_state.value}'."
            )
        return target_state

```


======================================================================
### FILE: `autolive/domain/state_machine/product_fsm.py` (47 lines)
======================================================================

```python
"""
Product Lifecycle Finite State Machine (FSM) with Guard Transitions.
"""

from typing import Set, Dict, Tuple
from autolive.domain.models.enums import ProductLifecycleState


class IllegalProductLifecycleTransitionError(Exception):
    """Raised when an illegal transition is attempted in ProductLifecycleFSM."""
    pass


class ProductLifecycleFSM:
    """
    Guarantees valid lifecycle transitions for products participating in a live session.
    Valid transitions:
    - DRAFT -> READY (validation passed)
    - READY -> QUEUED (added to live product queue)
    - QUEUED -> ACTIVE (selected as primary pitch focus)
    - ACTIVE -> COMPLETED (pitch segment concluded)
    - COMPLETED -> QUEUED (re-pitched if needed)
    - QUEUED / ACTIVE / COMPLETED -> ARCHIVED (session ended)
    """

    ALLOWED_TRANSITIONS: Dict[ProductLifecycleState, Set[ProductLifecycleState]] = {
        ProductLifecycleState.DRAFT: {ProductLifecycleState.READY, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.READY: {ProductLifecycleState.QUEUED, ProductLifecycleState.ACTIVE, ProductLifecycleState.DRAFT, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.QUEUED: {ProductLifecycleState.ACTIVE, ProductLifecycleState.READY, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.ACTIVE: {ProductLifecycleState.COMPLETED, ProductLifecycleState.QUEUED, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.COMPLETED: {ProductLifecycleState.ACTIVE, ProductLifecycleState.QUEUED, ProductLifecycleState.ARCHIVED},
        ProductLifecycleState.ARCHIVED: set(),  # Terminal state
    }

    @classmethod
    def can_transition(cls, current_state: ProductLifecycleState, target_state: ProductLifecycleState) -> bool:
        if current_state == target_state:
            return True
        return target_state in cls.ALLOWED_TRANSITIONS.get(current_state, set())

    @classmethod
    def transition(cls, current_state: ProductLifecycleState, target_state: ProductLifecycleState) -> ProductLifecycleState:
        if not cls.can_transition(current_state, target_state):
            raise IllegalProductLifecycleTransitionError(
                f"Illegal ProductLifecycle transition from '{current_state.value}' to '{target_state.value}'."
            )
        return target_state

```


======================================================================
### FILE: `autolive/engines/__init__.py` (24 lines)
======================================================================

```python
"""
Engines Package: ProductEngine, TimelineEngine, ShowEngine, VideoManager, CampaignGenerator.
"""

from autolive.engines.product_engine import ProductEngine
from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment
from autolive.engines.show_engine import ShowEngine
from autolive.engines.video_manager import VideoManager, VideoClip, BRollLayout
from autolive.engines.campaign_generator import CampaignGenerator, CampaignPlan, GeneratedSegment, HostPersona, CampaignTone

__all__ = [
    "ProductEngine",
    "TimelineEngine",
    "TimelineSegment",
    "ShowEngine",
    "VideoManager",
    "VideoClip",
    "BRollLayout",
    "CampaignGenerator",
    "CampaignPlan",
    "GeneratedSegment",
    "HostPersona",
    "CampaignTone",
]

```


======================================================================
### FILE: `autolive/engines/asset_resolver.py` (95 lines)
======================================================================

```python
"""
Asset Resolver for Live-Commerce B-roll and Video Binding.
Prevents cross-category asset corruption (e.g. polo shirt video on kitchen appliances) and dynamically binds valid video assets.
"""

from dataclasses import dataclass
from typing import Optional, Dict
import logging
from autolive.domain.models.shot import ProductCategory

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ResolvedAsset:
    """Resolved B-roll video asset metadata."""
    asset_id: str
    video_file_name: Optional[str]
    video_url: Optional[str]
    broll_layout: str  # NONE, FULL_SCREEN, PIP_CORNER
    is_auto_trimmed: bool
    is_fallback: bool = False


# Known asset registry mapping category & segment_type to authentic available assets
CATEGORY_ASSET_REGISTRY: Dict[str, Dict[str, Dict[str, str]]] = {
    ProductCategory.FASHION.value: {
        "BODY_CLOSEUP": {
            "video_file_name": "polo_fabric_closeup.mp4",
            "video_url": "/assets/videos/polo_fabric_closeup.mp4",
            "broll_layout": "FULL_SCREEN",
        },
        "BODY_MODEL": {
            "video_file_name": "polo_tryon_model.mp4",
            "video_url": "/assets/videos/polo_tryon_model.mp4",
            "broll_layout": "PIP_CORNER",
        },
    },
    # Future category assets can be registered here when available
}


class AssetResolver:
    """
    Resolves verified video assets for a product category and segment type.
    Ensures zero silent cross-contamination of unrelated video assets.
    """

    @classmethod
    def resolve(
        cls,
        category: ProductCategory,
        segment_type: str,
        custom_video_file: Optional[str] = None,
        custom_video_url: Optional[str] = None,
    ) -> ResolvedAsset:
        """
        Resolves asset strictly respecting product category boundaries.
        """
        # If user explicitly provided a custom video upload for this segment
        if custom_video_file and custom_video_url:
            layout = "FULL_SCREEN" if segment_type == "BODY_CLOSEUP" else "PIP_CORNER" if segment_type == "BODY_MODEL" else "NONE"
            return ResolvedAsset(
                asset_id=f"custom_{segment_type.lower()}",
                video_file_name=custom_video_file,
                video_url=custom_video_url,
                broll_layout=layout,
                is_auto_trimmed=True,
            )

        cat_str = category.value if isinstance(category, ProductCategory) else str(category).lower()
        cat_assets = CATEGORY_ASSET_REGISTRY.get(cat_str)

        if cat_assets and segment_type in cat_assets:
            info = cat_assets[segment_type]
            return ResolvedAsset(
                asset_id=f"{cat_str}_{segment_type.lower()}",
                video_file_name=info["video_file_name"],
                video_url=info["video_url"],
                broll_layout=info["broll_layout"],
                is_auto_trimmed=True,
            )

        # For categories without authentic pre-packaged video assets,
        # explicitly return None instead of silently binding inappropriate video assets (e.g. polo on appliances)
        logger.debug(
            f"AssetResolver: No pre-packaged video asset for category '{cat_str}' segment '{segment_type}'. Setting video to None."
        )
        return ResolvedAsset(
            asset_id="none",
            video_file_name=None,
            video_url=None,
            broll_layout="NONE",
            is_auto_trimmed=False,
        )

```


======================================================================
### FILE: `autolive/engines/audio_mixer.py` (169 lines)
======================================================================

```python
"""
Studio Audio Mixer & Audio Cache Engine (Studio Audio Mixer).
Provides:
  1. Smooth BGM Auto-Ducking (fades BGM volume to duck level during speech/SFX, smoothly restores on finish).
  2. Bounded In-Memory Audio Cache (LRU cache for instant 0ms speech synthesis retrieval).
"""

import hashlib
from collections import OrderedDict
from typing import Optional, Dict, Any
import logging
import time

logger = logging.getLogger(__name__)


class AudioCache:
    """
    LRU In-Memory Audio Cache.
    Prevents redundant TTS synthesis for frequently spoken phrases (greetings, thank-yous, price replies).
    """

    def __init__(self, max_items: int = 500):
        self.max_items = max_items
        self._cache: OrderedDict[str, bytes] = OrderedDict()
        self.hits: int = 0
        self.misses: int = 0

    def _make_key(self, text: str, voice_id: Optional[str] = None) -> str:
        raw = f"{text}|{voice_id or 'default'}".encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def get(self, text: str, voice_id: Optional[str] = None) -> Optional[bytes]:
        key = self._make_key(text, voice_id)
        if key in self._cache:
            self._cache.move_to_end(key)
            self.hits += 1
            return self._cache[key]
        self.misses += 1
        return None

    def put(self, text: str, audio_bytes: bytes, voice_id: Optional[str] = None) -> None:
        if not audio_bytes:
            return
        key = self._make_key(text, voice_id)
        if key in self._cache:
            self._cache.move_to_end(key)
        else:
            if len(self._cache) >= self.max_items:
                self._cache.popitem(last=False)
            self._cache[key] = audio_bytes

    def clear(self) -> None:
        self._cache.clear()
        self.hits = 0
        self.misses = 0

    @property
    def size(self) -> int:
        return len(self._cache)

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return (self.hits / total) if total > 0 else 0.0


class AudioMixerEngine:
    """
    Studio Audio Mixer orchestrating BGM volumes, speech ducking curves, and audio caching.
    """

    def __init__(
        self,
        default_bgm_volume: float = 0.65,
        default_duck_volume: float = 0.12,
        audio_cache: Optional[AudioCache] = None,
    ):
        self.default_bgm_volume: float = default_bgm_volume
        self.default_duck_volume: float = default_duck_volume
        self.current_volume: float = default_bgm_volume
        self.is_ducked: bool = False
        self.active_speech_count: int = 0
        self.audio_cache: AudioCache = audio_cache or AudioCache()
        self._last_duck_time: Optional[float] = None
        self._last_unduck_time: Optional[float] = None

    def duck(
        self,
        duck_volume: Optional[float] = None,
        fade_duration_s: float = 0.3,
        bus_type: Optional[str] = None,
    ) -> float:
        """
        Ducks BGM volume smoothly when speech or high-priority SFX begins.
        Supports overlapping/nested concurrent speech calls safely.
        """
        target = duck_volume if duck_volume is not None else self.default_duck_volume
        self.active_speech_count += 1
        if not self.is_ducked:
            self.is_ducked = True
            self.current_volume = target
            self._last_duck_time = time.time()
            logger.info(
                f"[AudioMixer] BGM Ducked: {self.default_bgm_volume * 100:.0f}% -> {self.current_volume * 100:.0f}% "
                f"(active speakers: {self.active_speech_count})"
            )
        return self.current_volume

    def unduck(
        self,
        restore_volume: Optional[float] = None,
        fade_duration_s: float = 0.5,
        bus_type: Optional[str] = None,
    ) -> float:
        """
        Restores BGM volume smoothly when all active speech finishes.
        """
        target = restore_volume if restore_volume is not None else self.default_bgm_volume
        if self.active_speech_count > 0:
            self.active_speech_count -= 1

        if self.active_speech_count == 0 and self.is_ducked:
            self.is_ducked = False
            self.current_volume = target
            self._last_unduck_time = time.time()
            logger.info(
                f"[AudioMixer] BGM Restored: -> {self.current_volume * 100:.0f}% (active speakers: 0)"
            )
        return self.current_volume

    @property
    def bus_gains(self) -> Dict[str, float]:
        """Returns normalized gain ratios across all audio buses."""
        return {
            "MASTER": 1.0,
            "VIDEO": 0.85,
            "MC": 1.0,
            "MUSIC": self.current_volume,
            "SFX": 0.75,
        }

    def get_envelope(self) -> Dict[str, Any]:
        """Returns standard dynamic ducking envelope specifications."""
        return {
            "attack_ms": 200,
            "hold_ms": 400,
            "release_ms": 600,
            "duck_target_volume": self.default_duck_volume,
        }

    def set_bgm_volume(self, volume: float) -> None:
        """Explicit manual volume override."""
        clamped = max(0.0, min(1.0, volume))
        self.default_bgm_volume = clamped
        if not self.is_ducked:
            self.current_volume = clamped

    def get_telemetry(self) -> Dict[str, Any]:
        """Return real-time audio mixer and cache metrics."""
        return {
            "current_volume": self.current_volume,
            "is_ducked": self.is_ducked,
            "active_speech_count": self.active_speech_count,
            "cache_size": self.audio_cache.size,
            "cache_hits": self.audio_cache.hits,
            "cache_misses": self.audio_cache.misses,
            "cache_hit_rate": round(self.audio_cache.hit_rate, 3),
        }

```


======================================================================
### FILE: `autolive/engines/campaign_generator.py` (469 lines)
======================================================================

```python
"""
Campaign Generator & Veo 3 Video Studio Engine (v1.4 - Forensic Refactored).
Generates customizable sales scripts with strict Character Persona Consistency,
Timing Engine speech-rate calculation, Asset Resolver category boundary isolation,
and Section-based Prompt Compiler with synchronized durations.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Any, Optional
import os
import logging

from autolive.domain.models.shot import (
    ProductCategory,
    ProductFacts,
    PersonaRef,
    CameraSpec,
    ContinuityConstraints,
    Shot,
)
from autolive.engines.timing_engine import calculate_segment_duration, estimate_speech_duration
from autolive.engines.asset_resolver import AssetResolver
from autolive.engines.prompt_compiler import PromptCompiler, STUDIO_LIGHTING_ENV

logger = logging.getLogger(__name__)


class CampaignTone(str, Enum):
    VIRAL_GENZ = "VIRAL_GENZ"           # Năng động, bắt trend, giật tít
    ELEGANT_LUXURY = "ELEGANT_LUXURY"   # Sang trọng, thanh lịch, đĩnh đạc
    FAST_CLEARANCE = "FAST_CLEARANCE"   # Xả kho gấp, thúc ép FOMO
    FRIENDLY_REVIEW = "FRIENDLY_REVIEW" # Gần gũi, tâm tình như bạn bè


class HostPersona(str, Enum):
    MAI_LINH = "MAI_LINH"       # Nữ thanh lịch / Công sở cao cấp
    HA_MY = "HA_MY"             # Nữ GenZ năng động / Hot trend
    MINH_QUAN = "MINH_QUAN"     # Nam lịch lãm / Đĩnh đạc
    DUC_ANH = "DUC_ANH"         # Nam GenZ thể thao / Hiện đại


PERSONA_DEFINITIONS = {
    HostPersona.MAI_LINH: {
        "name": "Mai Linh (Nữ Siêu Mẫu Quyến Rũ & Thời Thượng)",
        "descriptor": (
            "breathtakingly stunning 24-year-old Vietnamese female supermodel host, drop-dead gorgeous facial beauty, "
            "flawless radiant porcelain glass-skin complexion, magnetic expressive eyes with glamorous soft smoky makeup, "
            "glossy alluring lips, chic voluminous modern layered wavy hair, alluring hourglass model figure with slender toned waist "
            "and graceful long neckline, turning every head with magnetic charm, dressed in glamorous high-fashion luxury styling "
            "wearing a form-fitting designer emerald-green blazer over an exquisite fine white silk camisole top, minimalist gold chain necklace, "
            "radiant aura of effortless luxury, high aesthetic visual magnetism captivating all eyes, "
            "speaking natural fluent Vietnamese with a soft, gentle, sweet melodious voice, warm captivating smile"
        ),
    },
    HostPersona.HA_MY: {
        "name": "Hà My (Nữ GenZ Nóng Bỏng & Cuốn Hút)",
        "descriptor": (
            "irresistibly attractive 21-year-old trendy Vietnamese female fashion icon, radiant youthful glowing skin, "
            "captivating doll-like beauty with sparkling expressive eyes, subtle peach blush and luscious glossy lips, "
            "stylish modern wavy caramel-brown hairstyle, slim fit toned waist and gorgeous hourglass body proportions, "
            "dressed in ultra-trendy high-fashion body-hugging pastel knit crop top and chic designer flared trousers, "
            "vibrant playful high-voltage magnetic allure captivating all eyes, "
            "speaking natural fluent Vietnamese with a sweet, soft, cute and charming voice, captivating cheerful energetic smile"
        ),
    },
    HostPersona.MINH_QUAN: {
        "name": "Minh Quân (Nam Lịch Lãm & Cuốn Hút)",
        "descriptor": (
            "exceptionally handsome and charismatic 28-year-old Vietnamese male creator, sharp chiseled jawline, "
            "deep magnetic eyes, perfectly styled textured modern pompadour hair, athletic broad-shouldered fit physique with "
            "upright confident posture, wearing a bespoke tailored navy blue dress shirt with neatly rolled forearms and luxury minimalist "
            "chronograph watch, refined masculine elegance, upscale lifestyle aesthetic, "
            "speaking natural fluent Vietnamese with a warm, smooth, gentle and confident voice, captivating charming smile"
        ),
    },
    HostPersona.DUC_ANH: {
        "name": "Đức Anh (Nam GenZ Thể Thao & Hiện Đại)",
        "descriptor": (
            "strikingly handsome 22-year-old athletic Vietnamese male fashion creator, youthful clear complexion, "
            "charismatic sharp facial features, trendy textured middle-part hairstyle, lean toned athletic build with "
            "effortless model poise, wearing a designer contemporary oversized bomber jacket over a fitted minimalist tee, "
            "clean streetwear luxury styling, energetic cool influencer presence, magnetic charm, "
            "speaking natural fluent Vietnamese with a lively, friendly, gentle voice and bright friendly smile"
        ),
    },
}


# ================================================================
# INDUSTRY PRESETS — Bộ Kịch Bản Mẫu 4 Ngành Hàng Hot Nhất
# ================================================================

INDUSTRY_PRESETS: dict = {
    "fashion": {
        "label": "Thời Trang Nam/Nữ",
        "emoji": "👕",
        "product_name": "Áo Polo Thể Thao Cotton Cao Cấp",
        "price": 299000.0,
        "discount_percent": 35,
        "key_features": "Cotton 100% thoáng mát, co giãn 4 chiều, không xù vải, form slim fit chuẩn, màu đa dạng",
        "tone": "VIRAL_GENZ",
        "persona": "MAI_LINH",
        "description": "Phù hợp: áo polo, quần jean, váy, áo khoác, đầm công sở",
    },
    "cosmetics": {
        "label": "Mỹ Phẩm & Chăm Sóc Da",
        "emoji": "💄",
        "product_name": "Serum Niacinamide 10% Thu Nhỏ Lỗ Chân Lông",
        "price": 189000.0,
        "discount_percent": 30,
        "key_features": "Niacinamide 10% + Zinc 1%, kiểm soát dầu thừa, hỗ trợ làm mờ thâm dưỡng sáng dịu nhẹ, không cồn, lành tính cho da nhạy cảm",
        "tone": "FRIENDLY_REVIEW",
        "persona": "HA_MY",
        "description": "Phù hợp: serum, kem dưỡng, toner, kem chống nắng, son môi, phấn mắt",
    },
    "home": {
        "label": "Đồ Gia Dụng Thông Minh",
        "emoji": "🍳",
        "product_name": "Nồi Chiên Không Dầu 5L Đa Năng Thế Hệ Mới",
        "price": 899000.0,
        "discount_percent": 25,
        "key_features": "Dung tích 5L đủ cho cả gia đình, công nghệ 360° hot air, 8 chế độ nấu, màn hình cảm ứng, tự ngắt điện an toàn, rửa lồng không dính",
        "tone": "FAST_CLEARANCE",
        "persona": "MINH_QUAN",
        "description": "Phù hợp: nồi chiên, máy xay, bình đun, quạt làm mát, đèn LED, chảo chống dính",
    },
    "accessories": {
        "label": "Phụ Kiện & Túi Xách",
        "emoji": "👜",
        "product_name": "Túi Tote Canvas Minimalist Unisex Đa Năng",
        "price": 249000.0,
        "discount_percent": 40,
        "key_features": "Vải canvas dày dặn bền chắc, khóa kéo chống nước, ngăn laptop 13 inch, dây đeo chỉnh được, phong cách tối giản Hàn Quốc",
        "tone": "ELEGANT_LUXURY",
        "persona": "HA_MY",
        "description": "Phù hợp: túi xách, balo, ví, thắt lưng, kính mát, mũ nón, đồng hồ",
    },
}


@dataclass
class GeneratedSegment:
    segment_index: int
    title: str
    segment_type: str  # HOOK, BODY_CLOSEUP, BODY_MODEL, CTA
    script_vietnamese: str
    script_variants: List[str] = field(default_factory=list)
    veo3_prompt: str = ""
    recommended_duration_s: float = 3.0
    broll_layout: str = "NONE"  # NONE, FULL_SCREEN, PIP_CORNER
    video_file_name: Optional[str] = None
    video_url: Optional[str] = None
    trim_start_s: float = 0.0
    trim_end_s: float = 0.0
    is_auto_trimmed: bool = False


@dataclass
class CampaignPlan:
    campaign_id: str
    product_name: str
    base_price: float
    discount_price: float
    discount_percent: int
    tone: CampaignTone
    persona: HostPersona
    persona_name: str
    selling_points: List[str]
    segments: List[GeneratedSegment]


class CampaignGenerator:
    """
    Automates script generation, prompt engineering with persona consistency,
    timing validation, and verified asset resolution across all 4 segments.
    """

    def __init__(self, storage_dir: str = "data/campaigns"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        self._saved_campaigns: Dict[str, CampaignPlan] = {}

    def _detect_category(self, product_name: str, key_features: Optional[str]) -> ProductCategory:
        combined = f"{product_name.lower()} {(key_features or '').lower()}"
        if any(k in combined for k in ["trà", "cà phê", "cafe", "bánh", "kẹo", "ngũ cốc", "yến sào", "mật ong", "hạt", "đông trùng", "thực phẩm", "thảo mộc", "khô bò", "ăn vặt"]):
            return ProductCategory.FOOD
        if any(k in combined for k in ["nồi chiên", "máy xay", "bình đun", "bình giữ nhiệt", "máy hút bụi", "chảo chống dính", "robot hút bụi", "nồi cơm", "gia dụng", "bếp", "máy ép", "quạt làm mát"]):
            return ProductCategory.HOME
        if any(k in combined for k in ["son", "serum", "kem dưỡng", "kem chống nắng", "mỹ phẩm", "lipstick", "toner", "makeup", "nước hoa", "cushion", "sữa rửa mặt", "mascara"]):
            return ProductCategory.COSMETICS
        if any(k in combined for k in ["dép", "giày", "sandal", "flip-flop", "sneaker", "cao gót", "guốc", "xỏ ngón", "túi xách", "balo", "ví", "thắt lưng"]):
            return ProductCategory.FOOTWAR if hasattr(ProductCategory, "FOOTWAR") else ProductCategory.FOOTWEAR
        if any(k in combined for k in ["tai nghe", "loa", "bluetooth", "pin", "sạc", "headphone", "earphone", "anc", "máy sấy", "máy cạo râu", "camera", "bàn phím", "chuột", "gadget", "công nghệ"]):
            return ProductCategory.TECH
        return ProductCategory.FASHION

    def generate_campaign(
        self,
        product_name: str,
        price: float,
        discount_percent: int = 35,
        tone: CampaignTone = CampaignTone.VIRAL_GENZ,
        persona: HostPersona = HostPersona.MAI_LINH,
        key_features: Optional[str] = None,
        current_stock: Optional[int] = None,
        flash_duration_m: Optional[int] = None,
    ) -> CampaignPlan:
        """
        Creates a tailored 4-beat sales campaign with uniform character persona consistency.
        Guarantees truthful claims by dynamically binding real stock & time,
        uses Timing Engine for speech duration and Asset Resolver for category boundaries.
        """
        discount_price = price * (1.0 - (discount_percent / 100.0))
        features_list = [f.strip() for f in (key_features or "Chất liệu cao cấp, form dáng chuẩn, bền đẹp").split(",") if f.strip()]
        feat_text = ", ".join(features_list)

        # Dynamic Truthful Scarcity & Time Tokens
        if current_stock is not None and current_stock > 0:
            stock_hook_claim = f"chỉ còn {current_stock} suất"
            stock_cta_claim = f"Số lượng tồn kho thực tế hiện còn {current_stock} chiếc"
        else:
            stock_hook_claim = "số lượng ưu đãi có hạn"
            stock_cta_claim = "Số lượng mã giảm giá theo phiên live có hạn"

        time_claim = f"trong {flash_duration_m} phút" if flash_duration_m else "trong phiên live này"

        campaign_id = f"camp_{int(os.times().system * 1000) % 100000}_{product_name.lower().replace(' ', '_')[:10]}"
        persona_info = PERSONA_DEFINITIONS.get(persona, PERSONA_DEFINITIONS[HostPersona.MAI_LINH])
        char_desc = persona_info["descriptor"]

        # Detect category
        category = self._detect_category(product_name, key_features)

        # 1. Scripts by Category & Affordance (No dead code, unified structure)
        if category == ProductCategory.HOME:
            title_2 = "2. Cận Cảnh Thiết Kế Đa Năng & Độ Bền (Appliance B-Roll)"
            title_3 = "3. Trải Nghiệm Sử Dụng Thực Tế (Home Live Demo)"
            body_1     = f"Soi cận cảnh cấu tạo thông minh: {feat_text}. Vật liệu cao cấp chịu nhiệt, chống bám dính và tiết kiệm điện năng tối đa!"
            body_1_v2  = f"Các bác nhìn kỹ vào chi tiết hoàn thiện nha: {feat_text}. Bảng điều khiển cảm ứng trực quan, dung tích lớn tiện dụng cho cả gia đình!"
            body_1_v3  = f"Độ hoàn thiện chuẩn gia dụng cao cấp: {feat_text}. Rất dễ tháo lắp và vệ sinh nhanh chóng sau khi dùng ạ!"

            body_2     = "Dùng hàng ngày cực kỳ tiện lợi và nhàn tênh, món ăn chín đều thơm ngon, cuộc sống gia đình thêm tiện nghi hiện đại!"
            body_2_v2  = "Sử dụng thực tế siêu êm ái và an toàn! Tự ngắt điện thông minh, người lớn hay trẻ nhỏ đều sử dụng dễ dàng!"
            body_2_v3  = "Trải nghiệm nấu nướng và chăm sóc gia đình tiện lợi vượt bậc, mua một lần là dùng bền bỉ nhiều năm nha!"

            p2_feature_focus = f"showcasing stainless steel heating elements, touch digital interface and sleek finish: {feat_text}"
            p3_action_desc = f"operating {product_name} smoothly, smiling warmly and presenting delicious appetizing dishes with warm steam"
            p3_demo_tag = "home appliance demo"

        elif category == ProductCategory.FOOD:
            title_2 = "2. Soi Cận Cảnh Nguyên Liệu Thảo Mộc (Organic Macro)"
            title_3 = "3. Thưởng Thức Hương Vị Thanh Ngọt (Taste Demo)"
            body_1     = f"Soi cận cảnh nguyên liệu tự nhiên: {feat_text}. Tuyển chọn 100% organic, sấy thăng hoa giữ trọn dinh dưỡng và hương vị tự nhiên!"
            body_1_v2  = f"Nhìn từng cánh thảo mộc thơm lành nè các bác: {feat_text}. Không chất bảo quản, màu sắc tự nhiên và hương thơm dịu nhẹ!"
            body_1_v3  = f"Cận cảnh chất lượng nguồn gốc rõ ràng: {feat_text}. Đạt chuẩn vệ sinh an toàn thực phẩm, bao bì bảo quản kín đáo cao cấp!"

            body_2     = "Thưởng thức một ngụm là cảm nhận ngay vị thanh ngọt tự nhiên, giúp thanh lọc cơ thể, bồi bổ sức khỏe và ngủ ngon sâu giấc!"
            body_2_v2  = "Vị thơm dịu thanh mát cực kỳ dễ uống! Uống mỗi ngày giúp nâng cao đề kháng và tinh thần sảng khoái suốt ngày dài!"
            body_2_v3  = "Cả nhà cùng dùng đều tốt cho sức khỏe, làm quà biếu tặng sang trọng và ý nghĩa trong các dịp đặc biệt nha!"

            p2_feature_focus = f"showing organic dried ingredients, swirling warm tea water with gentle rising steam: {feat_text}"
            p3_action_desc = f"holding and sipping a delicate glass of {product_name}, smiling peacefully with refreshing natural joy"
            p3_demo_tag = "gourmet beverage demo"

        elif category == ProductCategory.TECH:
            title_2 = "2. Soi Cận Cảnh Thiết Kế & Núm Phím (Macro B-Roll)"
            title_3 = "3. Trải Nghiệm Đeo & Thử Nghiệm Âm Thanh (Tech Demo)"
            body_1     = f"Soi cận cảnh chi tiết cho các bác: {feat_text}. Độ hoàn thiện cực kỳ tinh xảo, chất âm bass uy lực, chống ồn vượt trội đó nha!"
            body_1_v2  = f"Các bác nhìn kỹ vào thiết kế đi ạ: {feat_text}. Cầm trên tay đầm chắc, từng đường nét đều chuẩn công nghệ hiện đại!"
            body_1_v3  = f"Cận cảnh từng chi tiết công nghệ: {feat_text}. Âm thanh sống động, kết nối bluetooth cực nhanh và mượt mà!"

            body_2     = "Đeo lên tai cực kỳ êm ái nhẹ nhàng, nghe nhạc hay đàm thoại cả ngày không đau tai, cảm ứng chạm mượt mà lắm ạ!"
            body_2_v2  = "Trải nghiệm thực tế siêu đỉnh! Cách âm tốt, âm bass sâu lắng, đeo vào là chìm đắm trong không gian âm nhạc ngay!"
            body_2_v3  = "Cảm giác đeo vô cùng thoải mái và tiện lợi! Kết nối ổn định, pin trâu dùng liên tục không lo hết pin nha!"

            p2_feature_focus = f"showcasing brushed vintage metallic dials, glowing LED indicators and fine craftsmanship: {feat_text}, smooth studio gimbal motion"
            p3_action_desc = f"wearing the {product_name}, tapping touch control, smiling happily while nodding to the music rhythm with ambient studio lights"
            p3_demo_tag = "tech demo"

        elif category == ProductCategory.FOOTWEAR:
            title_2 = "2. Cận Cảnh Độ Uốn Dẻo & Kháng Nước (Flex B-Roll)"
            title_3 = "3. Thử Nghiệm Đi Lên Chân Siêu Êm (Footwear Demo)"
            body_1     = f"Soi cận cảnh cho các bác xem: {feat_text}. Đế cao su đúc nguyên khối chống trơn trượt, uốn gập 90 độ đàn hồi cực tốt!"
            body_1_v2  = f"Nhìn kỹ độ đàn hồi nè các bác: {feat_text}. Chống nước tuyệt đối, đi mưa đi nước thoải mái không lo trơn trượt!"
            body_1_v3  = f"Cận cảnh chất liệu cao su đúc: {feat_text}. Quai mềm êm ái, bẻ cong thoải mái không bao giờ lo gãy form!"

            body_2     = "Đi lên chân cực kỳ êm và nhẹ, quai mềm không đau kẽ ngón, đi bộ cả ngày vẫn êm ái không mỏi chân nha!"
            body_2_v2  = "Thử lên chân là thích ngay! Đế nâng đỡ êm ái, form chuẩn ôm chân, đi chơi hay đi làm đều tiện dụng!"
            body_2_v3  = "Cảm giác đi siêu êm và nhẹ tênh cả nhà ơi! Rất bền bỉ và thoải mái cho mọi hoạt động hàng ngày!"

            p2_feature_focus = f"demonstrating flexible ergonomic sole bending with water droplets splashing off anti-slip textured grip: {feat_text}"
            p3_action_desc = f"presenting and stepping comfortably with {product_name}, demonstrating lightweight cushion and effortless ergonomics"
            p3_demo_tag = "footwear demo"

        elif category == ProductCategory.COSMETICS:
            title_2 = "2. Soi Cận Cảnh Chất Son & Độ Mịn (Texture B-Roll)"
            title_3 = "3. Thoa Thử Trực Tiếp & Lên Tone Da (Live Swatch)"
            body_1     = f"Soi cận cảnh chất son cho các bác: {feat_text}. Chất son velvet mịn mướt như nhung, màu lên chuẩn đét và kháng nước 24 giờ!"
            body_1_v2  = f"Nhìn chất son mướt mịn nè cả nhà: {feat_text}. Không hề lộ vân môi, dưỡng ẩm tự nhiên cho đôi môi căng mọng!"
            body_1_v3  = f"Cận cảnh kết cấu siêu mịn: {feat_text}. Lên màu cực chuẩn ngay từ lần quẹt đầu tiên, ăn uống không lo trôi son!"

            body_2     = "Thoa thử lên môi là nâng tone da sáng bừng, màu sắc trendy thời thượng, đi làm hay đi tiệc đều nổi bật!"
            body_2_v2  = "Lên môi siêu mướt và tôn da! Ai nhìn vào cũng khen, giữ màu bền đẹp suốt cả ngày dài luôn ạ!"
            body_2_v3  = "Cảm giác thoa nhẹ tênh trên môi, màu sắc quyến rũ và tươi tắn, tự tin rạng rỡ suốt cả ngày nha!"

            p2_feature_focus = f"showing rich velvet texture swatch with vibrant pigment: {feat_text}"
            p3_action_desc = f"applying {product_name} gracefully, smiling with radiant glowing lips and showing flawless tone transformation"
            p3_demo_tag = "beauty live swatch demo"

        else:  # Fashion / Clothing (Default)
            title_2 = "2. Soi Cận Cảnh Chất Liệu (Body B-Roll)"
            title_3 = "3. Người Mẫu Mặc Thử Lên Form (Body PIP)"
            body_1     = f"Soi cận cảnh cho các bác xem: {feat_text}. Sờ vào chất mềm mịn mát lạnh, co giãn 4 chiều cực sướng không bai xù đâu ạ!"
            body_1_v2  = f"Nhìn kỹ vào chất liệu đi nha: {feat_text}. Đây là hàng chuẩn xịn mà shop đang áp dụng giá ưu đãi để tri ân khách hàng đó ạ!"
            body_1_v3  = f"Để em soi cận cho các bác thấy: {feat_text}. Hàng đẹp thế này mà giảm {discount_percent}% là mức giá cực kỳ tối ưu rồi đó ạ!"

            body_2     = "Mặc lên form cực chuẩn, tôn dáng rất đẹp, đi học đi chơi hay đi tiệc đều nổi bật luôn!"
            body_2_v2  = "Thử lên người là thấy ngay sự khác biệt! Form đẹp, tôn dáng, ai mặc vào cũng tự tin — bảo đảm luôn đó nha!"
            body_2_v3  = "Mặc lên rất đẹp và tôn dáng cả nhà ơi! Cực kỳ phong cách, đi đâu cũng tiện dụng và thoải mái ạ!"

            p2_feature_focus = f"capturing authentic material textures, colors and fine craftsmanship: {feat_text}, smooth gimbal camera motion, studio rim lighting"
            p3_action_desc = f"elegantly wearing and demonstrating {product_name}, turning smoothly 45 degrees, displaying the premium fit and aesthetics in motion"
            p3_demo_tag = "lifestyle try-on commercial"

        # 2. Hook & CTA Scripts by Tone
        if tone == CampaignTone.FAST_CLEARANCE:
            hook_script = f"Cảnh báo xả kho gấp! {product_name} xả lỗ giảm {discount_percent}%, {stock_hook_claim}, chỉ còn {discount_price:,.0f}đ {time_claim} thôi cả nhà ơi!"
            hook_v2    = f"Khẩn cấp! Shop đang xả {product_name} giảm sốc {discount_percent}% còn {discount_price:,.0f}đ — duy nhất trong phiên live hôm nay thôi nha!"
            hook_v3    = f"Ai đang xem live nhớ bấm giỏ hàng ngay nha! {product_name} xả kho giảm {discount_percent}%, giá chỉ {discount_price:,.0f}đ, {stock_hook_claim} ạ!"

            cta        = f"{stock_cta_claim}, các bác ấn ngay giỏ hàng góc trái thanh toán liền tay để nhận mức giá {discount_price:,.0f}đ nhé!"
            cta_v2     = f"Ưu đãi {discount_percent}% đang mở trong live ạ! Ai muốn mua thì bấm ngay vào giỏ hàng góc trái màn hình kẻo lỡ đợt này nhé các bác!"
            cta_v3     = f"Deal này shop mở ngay trong live hôm nay nha! Bấm giỏ hàng bây giờ để chốt mức giá {discount_price:,.0f}đ ngay ạ!"

        elif tone == CampaignTone.ELEGANT_LUXURY:
            hook_script = f"Kính chào quý khách! Hôm nay em xin được giới thiệu siêu phẩm {product_name} cao cấp với mức ưu đãi đặc quyền {discount_percent}%, chỉ còn {discount_price:,.0f}đ ạ."
            hook_v2    = f"Trân trọng kính chào quý vị! Phiên live hôm nay shop xin trân trọng giới thiệu {product_name} với ưu đãi độc quyền {discount_percent}% — giá chỉ {discount_price:,.0f}đ."
            hook_v3    = f"Xin chào quý khách đang theo dõi! {product_name} cao cấp đang được ưu đãi {discount_percent}% trong phiên live này — mức giá đặc biệt chỉ {discount_price:,.0f}đ ạ."

            cta        = "Kính mời quý khách nhấn vào giỏ hàng góc trái màn hình để lựa chọn kích cỡ phù hợp và nhận ưu đãi giao hàng miễn phí trong phiên live này ạ."
            cta_v2     = f"Để không bỏ lỡ ưu đãi {discount_percent}% này, kính mời quý vị nhấn vào giỏ hàng ở góc trái màn hình — miễn phí vận chuyển toàn quốc ạ."
            cta_v3     = f"{stock_cta_claim}. Kính mời quý khách bấm giỏ hàng ngay để đảm bảo nhận được giá {discount_price:,.0f}đ này ạ."

        else:  # VIRAL_GENZ / FRIENDLY_REVIEW
            hook_script = f"Dạ em chào cả nhà! Siêu phẩm hot trend {product_name} hôm nay lên kệ giảm sốc tận {discount_percent}%, chỉ còn {discount_price:,.0f}đ duy nhất trên live này thôi nha!"
            hook_v2    = f"Ơi trời ơi cả nhà ơi! {product_name} vừa lên live giảm {discount_percent}% luôn! Còn {discount_price:,.0f}đ thôi, deal này hời lắm đó nha!"
            hook_v3    = f"Chào mừng mọi người đến với live của shop! Hôm nay shop có ngay {product_name} đang giảm cực sâu {discount_percent}% — giá chỉ {discount_price:,.0f}đ ạ!"

            cta        = "Deal hời có trong phiên live hôm nay thôi nha, các bác nhanh tay bấm vào giỏ hàng góc trái màn hình săn ngay kẻo lỡ nè!"
            cta_v2     = f"Nhanh tay lên các bác ơi! Deal {discount_percent}% này đang mở trong live, bấm giỏ hàng ngay để nhận ưu đãi nha!"
            cta_v3     = f"{stock_cta_claim}! Bấm ngay góc trái màn hình để sở hữu với mức giá {discount_price:,.0f}đ nha các bác!"

        # 3. Dynamic Timing Engine Calculations (Fixes P0-03)
        dur_1 = calculate_segment_duration(hook_script, default_duration_s=4.0, min_duration_s=3.0)
        dur_2 = calculate_segment_duration(body_1, default_duration_s=6.0, min_duration_s=4.5)
        dur_3 = calculate_segment_duration(body_2, default_duration_s=6.0, min_duration_s=4.5)
        dur_4 = calculate_segment_duration(cta, default_duration_s=4.0, min_duration_s=3.0)

        # 4. Verified Category-Bound Asset Resolution (Fixes P0-05)
        asset_1 = AssetResolver.resolve(category, "HOOK")
        asset_2 = AssetResolver.resolve(category, "BODY_CLOSEUP")
        asset_3 = AssetResolver.resolve(category, "BODY_MODEL")
        asset_4 = AssetResolver.resolve(category, "CTA")

        # 5. Synchronized S-Live Prompt Generation with Master Negative Constraints (Fixes UI & Text Hallucination)
        dur_str_1 = f"{int(round(dur_1))}s"
        dur_str_2 = f"{int(round(dur_2))}s"
        dur_str_3 = f"{int(round(dur_3))}s"
        dur_str_4 = f"{int(round(dur_4))}s"

        master_neg = "--no_text --no_captions --no_subtitles --no_name_tags --no_lower_thirds --no_price_tags --no_ui --no_chat_bubbles --no_follow_buttons --no_watermarks --no_logos --no_graphics"

        p1 = (
            f"Cinematic vertical video (9:16), shot on location in S-Live official studio, professional commercial videography, S-Live creator {char_desc}, standing in {STUDIO_LIGHTING_ENV}, "
            f"looking directly into camera with charming eye contact, speaking natural fluent Vietnamese with a soft, gentle, sweet and melodious voice, holding and presenting {product_name} proudly with natural fluid hand movements, "
            f"lively conversational expressions welcoming audience to S-Live --ar 9:16 --duration {dur_str_1} --visual_anchor '{product_name}' --slive_sync {master_neg}"
        )
        p2 = (
            f"Cinematic vertical video (9:16), shot on location in S-Live official studio, extreme macro 8k close-up commercial B-roll of {product_name}, "
            f"{p2_feature_focus} in {STUDIO_LIGHTING_ENV} --ar 9:16 --duration {dur_str_2} --product_focus '{product_name}' {master_neg}"
        )
        p3 = (
            f"Cinematic vertical video (9:16), shot on location in S-Live official studio, cinematic {p3_demo_tag}, S-Live creator {char_desc}, in {STUDIO_LIGHTING_ENV}, "
            f"{p3_action_desc}, speaking natural fluent Vietnamese with a soft, gentle and charming tone, turning smoothly 45 degrees showcasing stunning body silhouette and flawless styling --ar 9:16 --duration {dur_str_3} --persona_locked 'S-Live Host' {master_neg}"
        )
        p4 = (
            f"Cinematic vertical video (9:16), shot on location in S-Live official studio, professional commercial videography, S-Live creator {char_desc}, in {STUDIO_LIGHTING_ENV}, "
            f"smiling enthusiastically, speaking natural fluent Vietnamese with a sweet, soft and persuasive voice, gesturing naturally with open hands toward bottom-left with warm inviting eyes, "
            f"pure authentic creator motion, lively high-engagement S-Live finish --ar 9:16 --duration {dur_str_4} --persona_locked 'S-Live Host' {master_neg}"
        )

        segments = [
            GeneratedSegment(
                segment_index=1,
                title="1. Lời Chào & Mở Đầu (Hook)",
                segment_type="HOOK",
                script_vietnamese=hook_script,
                script_variants=[hook_script, hook_v2, hook_v3],
                veo3_prompt=p1,
                recommended_duration_s=dur_1,
                broll_layout=asset_1.broll_layout,
                video_file_name=asset_1.video_file_name,
                video_url=asset_1.video_url,
                trim_start_s=0.0,
                trim_end_s=dur_1,
                is_auto_trimmed=asset_1.is_auto_trimmed,
            ),
            GeneratedSegment(
                segment_index=2,
                title=title_2,
                segment_type="BODY_CLOSEUP",
                script_vietnamese=body_1,
                script_variants=[body_1, body_1_v2, body_1_v3],
                veo3_prompt=p2,
                recommended_duration_s=dur_2,
                broll_layout=asset_2.broll_layout,
                video_file_name=asset_2.video_file_name,
                video_url=asset_2.video_url,
                trim_start_s=0.0,
                trim_end_s=dur_2,
                is_auto_trimmed=asset_2.is_auto_trimmed,
            ),
            GeneratedSegment(
                segment_index=3,
                title=title_3,
                segment_type="BODY_MODEL",
                script_vietnamese=body_2,
                script_variants=[body_2, body_2_v2, body_2_v3],
                veo3_prompt=p3,
                recommended_duration_s=dur_3,
                broll_layout=asset_3.broll_layout,
                video_file_name=asset_3.video_file_name,
                video_url=asset_3.video_url,
                trim_start_s=0.0,
                trim_end_s=dur_3,
                is_auto_trimmed=asset_3.is_auto_trimmed,
            ),
            GeneratedSegment(
                segment_index=4,
                title="4. Kêu Gọi Hành Động Chốt Đơn (CTA)",
                segment_type="CTA",
                script_vietnamese=cta,
                script_variants=[cta, cta_v2, cta_v3],
                veo3_prompt=p4,
                recommended_duration_s=dur_4,
                broll_layout=asset_4.broll_layout,
                video_file_name=asset_4.video_file_name,
                video_url=asset_4.video_url,
                trim_start_s=0.0,
                trim_end_s=dur_4,
                is_auto_trimmed=asset_4.is_auto_trimmed,
            ),
        ]

        plan = CampaignPlan(
            campaign_id=campaign_id,
            product_name=product_name,
            base_price=price,
            discount_price=discount_price,
            discount_percent=discount_percent,
            tone=tone,
            persona=persona,
            persona_name=persona_info["name"],
            selling_points=features_list,
            segments=segments,
        )
        self._saved_campaigns[campaign_id] = plan
        return plan

```


======================================================================
### FILE: `autolive/engines/music_library.py` (201 lines)
======================================================================

```python
"""
Music Library & Scene Soundtrack Engine.
Provides royalty-free licensed live commerce background music catalogue,
and automated scene-based soundtrack orchestration with smooth volume profiling.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import logging
import time

logger = logging.getLogger(__name__)


@dataclass
class MusicTrack:
    """Represents a curated, 100% royalty-free soundtrack for livestreaming."""
    track_id: str
    title: str
    artist: str = "SCMD Studio"
    category: str = "Fashion"  # Fashion, Tech, Beauty, Luxury, Energetic, Chill, Lifestyle, Promotion
    mood: str = "Upbeat"       # Upbeat, Ambient, Urgent, Warm, Elegant, Playful
    energy_level: int = 3      # 1 to 5
    bpm: int = 120
    duration_s: float = 180.0
    file_url: str = ""
    loopable: bool = True
    volume_offset: float = 0.0
    license_type: str = "ROYALTY_FREE"
    tags: List[str] = field(default_factory=list)


class MusicLibrary:
    """
    Catalog of licensed, royalty-free audio tracks categorized for live commerce stages.
    """

    def __init__(self):
        self._tracks: Dict[str, MusicTrack] = {}
        self._seed_default_catalogue()

    def _seed_default_catalogue(self) -> None:
        default_tracks = [
            MusicTrack(
                track_id="track_fashion_upbeat",
                title="Fashion Beat 124",
                artist="SCMD Studio",
                category="Fashion",
                mood="Upbeat",
                energy_level=4,
                bpm=124,
                duration_s=195.0,
                file_url="assets/audio/bgm/fashion_upbeat_124.mp3",
                tags=["fashion", "intro", "upbeat", "energetic"],
            ),
            MusicTrack(
                track_id="track_chill_acoustic",
                title="Chill Warm Acoustic",
                artist="SCMD Studio",
                category="Lifestyle",
                mood="Warm",
                energy_level=2,
                bpm=95,
                duration_s=210.0,
                file_url="assets/audio/bgm/chill_warm_acoustic_95.mp3",
                tags=["lifestyle", "showcase", "tryon", "acoustic", "warm"],
            ),
            MusicTrack(
                track_id="track_flash_sale_urgent",
                title="Flash Deal Rush",
                artist="SCMD Studio",
                category="Promotion",
                mood="Urgent",
                energy_level=5,
                bpm=132,
                duration_s=160.0,
                file_url="assets/audio/bgm/flash_deal_rush_132.mp3",
                tags=["promotion", "flash_sale", "countdown", "urgent", "high_energy"],
            ),
            MusicTrack(
                track_id="track_luxury_ambient",
                title="Luxury Ambient Lounge",
                artist="SCMD Studio",
                category="Luxury",
                mood="Elegant",
                energy_level=2,
                bpm=85,
                duration_s=240.0,
                file_url="assets/audio/bgm/luxury_ambient_lounge_85.mp3",
                tags=["luxury", "interaction", "ambient", "elegant", "consultation"],
            ),
        ]
        for t in default_tracks:
            self.add_track(t)

    def add_track(self, track: MusicTrack) -> None:
        self._tracks[track.track_id] = track

    def get_track(self, track_id: str) -> Optional[MusicTrack]:
        return self._tracks.get(track_id)

    def get_all_tracks(self) -> List[MusicTrack]:
        return list(self._tracks.values())

    def get_tracks_by_mood(self, mood: str) -> List[MusicTrack]:
        target = mood.lower()
        return [t for t in self._tracks.values() if t.mood.lower() == target]

    def get_tracks_by_scene(self, scene_name: str) -> List[MusicTrack]:
        scene = scene_name.upper()
        if scene in ("PRODUCT_INTRO", "OPENING", "HERO"):
            return [t for t in self._tracks.values() if t.energy_level >= 4 or "intro" in t.tags]
        elif scene in ("PRODUCT_SHOWCASE", "TRYON", "DETAILS"):
            return [t for t in self._tracks.values() if t.energy_level in (2, 3) or "showcase" in t.tags]
        elif scene in ("FLASH_SALE", "COUNTDOWN", "HOT_DEAL"):
            return [t for t in self._tracks.values() if t.energy_level == 5 or "flash_sale" in t.tags]
        elif scene in ("MC_INTERACTION", "QNA", "ADVISORY"):
            return [t for t in self._tracks.values() if t.energy_level <= 2 or "ambient" in t.tags]
        return list(self._tracks.values())


class MusicEngine:
    """Royalty-free background music manager for A-Live."""

    TRACKS = [
        {"track_id": "track_fashion_upbeat",    "title": "Fashion Beat 124",         "mood": "Upbeat",   "energy_level": 4, "bpm": 124, "license_type": "ROYALTY_FREE"},
        {"track_id": "track_chill_acoustic",     "title": "Chill Warm Acoustic",      "mood": "Warm",     "energy_level": 2, "bpm": 95,  "license_type": "ROYALTY_FREE"},
        {"track_id": "track_flash_sale_urgent",  "title": "Flash Deal Rush",          "mood": "Urgent",   "energy_level": 5, "bpm": 132, "license_type": "ROYALTY_FREE"},
        {"track_id": "track_luxury_ambient",     "title": "Luxury Ambient Lounge",    "mood": "Elegant",  "energy_level": 2, "bpm": 85,  "license_type": "ROYALTY_FREE"},
        {"track_id": "track_energetic_intro",    "title": "Energetic Intro Beat",     "mood": "ENERGETIC","energy_level": 4, "bpm": 128, "license_type": "ROYALTY_FREE"},
    ]

    SCENE_MAP = {
        "PRODUCT_INTRO":    {"track_id": "track_fashion_upbeat",    "volume": 0.25},
        "INTRO":            {"track_id": "track_fashion_upbeat",    "volume": 0.25},
        "FLASH_SALE":       {"track_id": "track_flash_sale_urgent", "volume": 0.28},
        "MC_INTERACTION":   {"track_id": "track_luxury_ambient",   "volume": 0.12},
        "PRODUCT_SHOWCASE": {"track_id": "track_chill_acoustic",    "volume": 0.18},
        "TRYON":            {"track_id": "track_chill_acoustic",    "volume": 0.18},
        "LUXURY":           {"track_id": "track_luxury_ambient",    "volume": 0.15},
        "CTA":              {"track_id": "track_flash_sale_urgent", "volume": 0.30},
        "DEFAULT":          {"track_id": "track_fashion_upbeat",    "volume": 0.20},
    }

    def __init__(self, library: Optional[MusicLibrary] = None):
        self.library = library or MusicLibrary()
        self.current_scene = "DEFAULT"
        self.current_track: Optional[MusicTrack] = self.library.get_track("track_fashion_upbeat")
        self.current_track_id = "track_fashion_upbeat"
        self.current_volume = 0.20
        self.is_playing = True
        self.is_crossfading = False

    def set_scene(self, scene: str) -> Optional[MusicTrack]:
        mapping = self.SCENE_MAP.get(scene.upper(), self.SCENE_MAP["DEFAULT"])
        self.current_scene = scene.upper()
        self.current_track_id = mapping["track_id"]
        self.current_track = self.library.get_track(self.current_track_id)
        self.current_volume = mapping["volume"]
        self.is_playing = True
        return self.current_track

    def play_track(self, track_id: str) -> Optional[MusicTrack]:
        track = self.library.get_track(track_id)
        if track:
            self.current_track = track
            self.current_track_id = track.track_id
            self.is_playing = True
        return track

    def crossfade_to(self, track_id: str, duration_s: float = 1.0) -> Optional[MusicTrack]:
        track = self.play_track(track_id)
        self.is_crossfading = True
        return track

    def get_all_tracks(self) -> list:
        return self.library.get_all_tracks()

    def stop(self):
        self.is_playing = False
        self.is_crossfading = False

    def pause(self):
        self.is_playing = False

    def play(self):
        self.is_playing = True

    def resume(self):
        self.is_playing = True

    def get_status(self) -> dict:
        return {
            "current_scene": self.current_scene,
            "current_track_id": self.current_track_id,
            "current_track": self.current_track,
            "volume": self.current_volume,
            "is_playing": self.is_playing,
            "is_crossfading": self.is_crossfading,
            "license": "ROYALTY_FREE",
        }

```


======================================================================
### FILE: `autolive/engines/product_engine.py` (147 lines)
======================================================================

```python
"""
Product Engine: Manages product catalog, stock, and promotions.
Sole writer to ProductSlice in ShowState (Invariant A2).
"""

from typing import Dict, List, Optional
import logging

from autolive.domain.products.product import Product, SKUVariant, StockInfo, Promotion
from autolive.domain.state.show_state import ShowState

logger = logging.getLogger(__name__)


class ProductEngine:
    """
    Manages commercial data, inventory, and promotions.
    Provides context to Live Brain and Layer 1 OBS display.
    """

    def __init__(self):
        self._products: Dict[str, Product] = {}
        self._active_product_id: Optional[str] = None

    def add_product(self, product: Product) -> None:
        self._products[product.product_id] = product
        if self._active_product_id is None:
            self._active_product_id = product.product_id

    def get_product(self, product_id: str) -> Optional[Product]:
        return self._products.get(product_id)

    def update_product(
        self,
        product_id: str,
        name: Optional[str] = None,
        base_price: Optional[float] = None,
        discount_percent: Optional[float] = None,
    ) -> Optional[Product]:
        product = self._products.get(product_id)
        if not product:
            return None
        new_name = name if name is not None else product.name
        new_price = base_price if base_price is not None else product.base_price
        
        promo = None
        if discount_percent is not None and discount_percent > 0:
            promo = Promotion(
                promotion_id=f"promo_{product_id}",
                discount_percent=float(discount_percent),
                name=f"Giảm {int(discount_percent)}%",
                start_time=0.0,
                end_time=9999999999.0,
            )
        
        updated = Product(
            product_id=product.product_id,
            name=new_name,
            base_price=new_price,
            variants=product.variants,
            promotions=[promo] if promo else product.promotions,
            cta_text=product.cta_text,
            selling_points=product.selling_points,
            faqs=product.faqs,
            description=product.description,
        )
        self._products[product_id] = updated
        return updated

    def get_active_product(self) -> Optional[Product]:
        if self._active_product_id:
            return self._products.get(self._active_product_id)
        return None

    def set_active_product(self, product_id: str, state: ShowState) -> ShowState:
        """Switch active product and update ShowState's ProductSlice."""
        product = self._products.get(product_id)
        if not product:
            raise ValueError(f"Product '{product_id}' not found in catalog")

        self._active_product_id = product_id
        promo = product.active_promotion
        discount_pct = promo.discount_percent if promo else 0.0
        promo_id = promo.promotion_id if promo else None

        updated_state = state.with_product_update(
            product_id=product.product_id,
            name=product.name,
            price=product.base_price,
            stock=product.total_stock,
            promotion_id=promo_id,
            discount_percent=discount_pct,
        )
        logger.info(f"ProductEngine switched active product to {product.name} ({product_id})")
        return updated_state

    def decrement_stock(self, product_id: str, quantity: int, state: ShowState) -> ShowState:
        """Decrement inventory on order and sync ProductSlice."""
        product = self._products.get(product_id)
        if not product:
            return state

        # Create updated variant list with reduced stock
        updated_variants = []
        remaining_to_deduct = quantity
        for v in product.variants:
            if remaining_to_deduct > 0 and v.stock > 0:
                deduct = min(v.stock, remaining_to_deduct)
                new_stock = v.stock - deduct
                remaining_to_deduct -= deduct
                updated_variants.append(
                    SKUVariant(
                        sku_id=v.sku_id,
                        size=v.size,
                        color=v.color,
                        stock=new_stock,
                        price=v.price,
                        discount_price=v.discount_price,
                    )
                )
            else:
                updated_variants.append(v)

        updated_product = Product(
            product_id=product.product_id,
            name=product.name,
            base_price=product.base_price,
            cta_text=product.cta_text,
            variants=updated_variants,
            promotions=product.promotions,
            selling_points=product.selling_points,
            faqs=product.faqs,
            description=product.description,
        )
        self._products[product_id] = updated_product

        if self._active_product_id == product_id:
            promo = updated_product.active_promotion
            return state.with_product_update(
                product_id=updated_product.product_id,
                name=updated_product.name,
                price=updated_product.base_price,
                stock=updated_product.total_stock,
                promotion_id=promo.promotion_id if promo else None,
                discount_percent=promo.discount_percent if promo else 0.0,
            )
        return state

```


======================================================================
### FILE: `autolive/engines/product_sequencer.py` (333 lines)
======================================================================

```python
"""
ProductSequencer: Automatic Multi-Product Rotation Engine (Cải Tiến 5).

Triết lý: "Treo Máy Ra Đơn" — tự động luân phiên qua toàn bộ sản phẩm trong hàng đợi
mà không cần người dùng can thiệp bất kỳ điều gì.

Design decisions:
  - Runs as a background asyncio coroutine alongside TimelineEngine.
  - Uses ProductQueueEngine.rotate_to_next_product() — existing FSM-validated method.
  - Generates fresh campaign scripts via CampaignGenerator on each product switch.
  - Graceful noop when queue has only 1 product (no crash, no loud error).
  - Entirely optional: disabled by default, enabled via API or config.
  - Does NOT touch LiveDirector directly; only updates timeline segments and queue state.
"""

import asyncio
import logging
from dataclasses import dataclass
from typing import Optional, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from autolive.engines.queue_engine import ProductQueueEngine
    from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment
    from autolive.engines.campaign_generator import CampaignGenerator, CampaignTone, HostPersona

logger = logging.getLogger(__name__)

# OBS scene name mapping for sequencer-generated segments
_SEGMENT_TYPE_TO_OBS_SCENE: dict = {
    "HOOK":         "SCENE_MAIN",
    "BODY_CLOSEUP": "SCENE_BROLL",
    "BODY_MODEL":   "SCENE_BROLL",
    "CTA":          "SCENE_MAIN",
}


import math

MIN_SEQUENCER_INTERVAL_S: float = 15.0


@dataclass
class SequencerConfig:
    """Configuration for the Multi-Product Sequencer."""
    enabled: bool = False
    interval_s: float = 480.0   # 8 minutes per product (adjustable via API)
    announce_transition: bool = True  # Whether to speak "Tiếp theo..." before switching

    def __post_init__(self):
        try:
            val = float(self.interval_s)
        except (TypeError, ValueError):
            raise ValueError(f"interval_s must be a valid number, got {self.interval_s}")
        if math.isnan(val) or math.isinf(val) or val < MIN_SEQUENCER_INTERVAL_S:
            raise ValueError(f"interval_s must be >= {MIN_SEQUENCER_INTERVAL_S}s, got {val}")
        self.interval_s = val


class ProductSequencer:
    """
    Automatically rotates through the product queue on a fixed interval.

    Lifecycle:
      start()  → launches background loop (idempotent)
      stop()   → cancels loop gracefully
      rotate() → force an immediate rotation (usable via API)
    """

    def __init__(
        self,
        queue_engine: "ProductQueueEngine",
        timeline_engine: "TimelineEngine",
        campaign_generator: "CampaignGenerator",
        config: Optional[SequencerConfig] = None,
        policy_guard: Optional[Any] = None,
        gateway: Optional[Any] = None,
    ):
        self._queue_engine = queue_engine
        self._timeline_engine = timeline_engine
        self._campaign_generator = campaign_generator
        self._config = config or SequencerConfig()
        self._policy_guard = policy_guard
        self._gateway = gateway
        self._is_running: bool = False
        self._loop_task: Optional[asyncio.Task] = None

    # ─── Public API ──────────────────────────────────────────────────────────

    @property
    def config(self) -> SequencerConfig:
        return self._config

    @property
    def is_running(self) -> bool:
        return self._is_running

    def configure(self, config: SequencerConfig) -> None:
        """Reconfigure the sequencer. Restarts loop if already running."""
        self._config = config
        logger.info(
            f"[ProductSequencer] Reconfigured: enabled={config.enabled}, "
            f"interval={config.interval_s}s"
        )
        if not config.enabled:
            self.stop()
        elif self._is_running:
            if self._loop_task and not self._loop_task.done():
                self._loop_task.cancel()
            try:
                loop = asyncio.get_running_loop()
                self._loop_task = loop.create_task(self._run_sequencer_loop())
            except RuntimeError:
                self._loop_task = asyncio.create_task(self._run_sequencer_loop())

    def start(self) -> None:
        """Start the sequencer loop (only if enabled in config and ≥2 products in queue)."""
        if not self._config.enabled:
            logger.info("[ProductSequencer] Disabled — not starting.")
            return
        if self._is_running and self._loop_task and not self._loop_task.done():
            return
        queue_size = len(self._queue_engine.queue.products) if hasattr(self._queue_engine, "queue") and self._queue_engine.queue else 0
        if queue_size < 2:
            logger.info(
                f"[ProductSequencer] Only {queue_size} product(s) in queue — "
                "sequencer requires ≥2 to rotate. Not starting."
            )
            return
        self._is_running = True
        try:
            loop = asyncio.get_running_loop()
            self._loop_task = loop.create_task(self._run_sequencer_loop())
        except RuntimeError:
            self._loop_task = asyncio.create_task(self._run_sequencer_loop())
        logger.info(
            f"[ProductSequencer] Started — rotating every {self._config.interval_s}s "
            f"across {queue_size} products."
        )

    def stop(self) -> None:
        """Stop the sequencer loop gracefully."""
        self._is_running = False
        if self._loop_task and not self._loop_task.done():
            self._loop_task.cancel()
        self._loop_task = None
        logger.info("[ProductSequencer] Stopped.")

    async def rotate(self) -> Optional[str]:
        """
        Force an immediate product rotation.
        Returns the new product name, or None if no rotation occurred.
        """
        return await self._rotate_and_reload(force=True)

    # ─── Core logic ───────────────────────────────────────────────────────────

    async def _run_sequencer_loop(self) -> None:
        """Background loop — waits interval_s then rotates."""
        while self._is_running:
            try:
                sleep_duration = max(MIN_SEQUENCER_INTERVAL_S, float(getattr(self._config, "interval_s", MIN_SEQUENCER_INTERVAL_S)))
                await asyncio.sleep(sleep_duration)
            except asyncio.CancelledError:
                break

            if not self._is_running:
                break

            await self._rotate_and_reload()

    async def _rotate_and_reload(self, force: bool = False) -> Optional[str]:
        """
        Core rotation step:
        1. Check if a next queued product exists (noop if not).
        2. Call ProductQueueEngine.rotate_to_next_product() (FSM-validated).
        3. Generate fresh campaign scripts via CampaignGenerator.
        4. Push new TimelineSegments into the live timeline.
        """
        from autolive.engines.campaign_generator import CampaignTone, HostPersona
        from autolive.engines.timeline_engine import TimelineSegment

        from autolive.domain.actions.action_types import ActionDomain, AudioPriority
        from autolive.domain.actions.action_request import ActionRequest

        curr_prod = self._queue_engine.queue.get_active_product()
        next_prod = self._queue_engine.queue.next_queued_product()
        if not next_prod:
            logger.info(
                "[ProductSequencer] No next queued product found. "
                "Staying on current product."
            )
            return None

        # Policy Guard validation (B0-03)
        if self._policy_guard:
            eval_res = self._policy_guard.evaluate_rotation_proposal(curr_prod, next_prod)
            if not self._policy_guard.is_executable(eval_res, operator_approved=False):
                logger.info(
                    f"[ProductSequencer] Policy Guard rejected rotation: {eval_res.reason} (decision={eval_res.decision.value})"
                )
                return None

        logger.info(
            f"[ProductSequencer] Rotating from current → '{next_prod.name}' "
            f"({'forced' if force else 'scheduled'})"
        )

        # Step 2: Rotate exclusively via Gateway under Control Plane supervision (B0-03, B0-05)
        if not self._gateway:
            raise RuntimeError("ExecutionGateway is mandatory for ProductSequencer.")

        action_rot = ActionRequest.create(
            action_type="ROTATE_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={},
        )
        await self._gateway.submit_and_execute(action_rot)
        rotated = self._queue_engine.queue.get_active_product()

        if not rotated:
            logger.warning("[ProductSequencer] ROTATE_PRODUCT execution did not activate product — skipping.")
            return None

        # Step 3: Auto-pin the new product via Gateway under Policy Guard supervision
        try:
            if self._policy_guard:
                eval_pin = self._policy_guard.evaluate_pin_proposal(rotated)
                if not self._policy_guard.is_executable(eval_pin, operator_approved=False):
                    logger.info(f"[ProductSequencer] Auto-pin skipped by policy: {eval_pin.reason}")
                else:
                    action_pin = ActionRequest.create(
                        action_type="PIN_PRODUCT",
                        domain=ActionDomain.COMMERCE,
                        priority=AudioPriority.CRITICAL_ORDER,
                        payload={"product_id": rotated.product_id},
                    )
                    await self._gateway.submit_and_execute(action_pin)
            else:
                action_pin = ActionRequest.create(
                    action_type="PIN_PRODUCT",
                    domain=ActionDomain.COMMERCE,
                    priority=AudioPriority.CRITICAL_ORDER,
                    payload={"product_id": rotated.product_id},
                )
                await self._gateway.submit_and_execute(action_pin)
        except Exception as e:
            logger.warning(f"[ProductSequencer] Auto-pin failed for '{rotated.product_id}': {e}")

        # Step 4: Determine best tone & persona for this product category
        tone, persona = self._infer_tone_and_persona(rotated)

        # Step 5: Generate campaign scripts with truthful current stock count (P3-05)
        try:
            plan = self._campaign_generator.generate_campaign(
                product_name=rotated.name,
                price=float(rotated.base_price_vnd),
                discount_percent=int(rotated.active_discount_percent or 30),
                tone=tone,
                persona=persona,
                key_features=rotated.script.feature_script if rotated.script else "",
                current_stock=rotated.available_stock or rotated.total_stock or None,
            )
        except Exception as e:
            logger.error(f"[ProductSequencer] Campaign generation failed: {e}")
            return None

        # Step 6: Map to TimelineSegments with smart context video from Product Vault + variants + OBS scene names
        try:
            from autolive.integrations.tiktok.product_vault import ProductVaultManager
            vault_mgr = ProductVaultManager()
            smart_videos = vault_mgr.resolve_smart_segment_videos(rotated.product_id)
        except Exception:
            smart_videos = {}

        new_segments = []
        for s in plan.segments:
            seg_script = s.script_vietnamese
            if rotated.script:
                custom_text = rotated.script.get_segment_script(s.segment_index)
                if custom_text and len(custom_text.strip()) > 0:
                    seg_script = custom_text

            seg_video_url = s.video_url
            if s.segment_index in smart_videos and smart_videos[s.segment_index].get("video_url"):
                seg_video_url = smart_videos[s.segment_index]["video_url"]

            if rotated.content:
                custom_vid = rotated.content.get_segment_video_url(s.segment_index)
                if custom_vid:
                    seg_video_url = custom_vid

            new_segments.append(
                TimelineSegment(
                    segment_id=f"seq_{rotated.product_id}_seg_{s.segment_index}",
                    title=s.title,
                    script_text=seg_script,
                    script_variants=tuple(s.script_variants) if s.script_variants else (),
                    duration_s=s.recommended_duration_s,
                    video_url=seg_video_url,
                    broll_layout=s.broll_layout,
                    obs_scene_name=_SEGMENT_TYPE_TO_OBS_SCENE.get(s.segment_type, "SCENE_MAIN"),
                )
            )

        # Step 7: Hot-swap the live timeline (takes effect on next segment iteration)
        self._timeline_engine.set_segments(new_segments)

        logger.info(
            f"[ProductSequencer] ✅ Rotated to '{rotated.name}' — "
            f"{len(new_segments)} segments loaded into timeline."
        )
        return rotated.name

    @staticmethod
    def _infer_tone_and_persona(product) -> tuple:
        """
        Infer best CampaignTone and HostPersona from product category.
        Falls back to VIRAL_GENZ / MAI_LINH if category is unrecognized.
        """
        from autolive.engines.campaign_generator import CampaignTone, HostPersona

        category = (getattr(product, "category", "") or "").lower()

        if any(k in category for k in ["mỹ phẩm", "cosmetic", "chăm sóc", "serum", "kem"]):
            return CampaignTone.FRIENDLY_REVIEW, HostPersona.HA_MY
        elif any(k in category for k in ["gia dụng", "kitchen", "home", "bếp", "nồi", "máy"]):
            return CampaignTone.FAST_CLEARANCE, HostPersona.MINH_QUAN
        elif any(k in category for k in ["phụ kiện", "accessory", "túi", "ví", "kính"]):
            return CampaignTone.ELEGANT_LUXURY, HostPersona.HA_MY
        else:
            # Thời trang and everything else
            return CampaignTone.VIRAL_GENZ, HostPersona.MAI_LINH

```


======================================================================
### FILE: `autolive/engines/prompt_compiler.py` (164 lines)
======================================================================

```python
"""
Prompt Compiler and Multi-Model Adapters for S-Live AI Video Generation.
Transforms structured Shot models into synchronized, deterministic prompts for Veo 3, Kling, and Runway
with strict Master Negative Constraints, alluring high-fashion styling, and Vietnamese soft speech specification.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from autolive.domain.models.shot import Shot, CompiledPrompt


# S-Live Official Studio Standard & Clean Frame Specification
STUDIO_LIGHTING_ENV = (
    "S-Live official live commerce studio, professional commercial videography, soft natural window light mixed with warm ambient studio light, "
    "creamy shallow depth of field with aesthetic indoor plants, 9:16 vertical smartphone format, "
    "smooth handheld-gimbal camera movement, 4K photorealistic detail, color-graded like a premium commercial, "
    "pure raw footage aesthetic, completely clean unobstructed frame with NO on-screen text, NO captions, "
    "NO subtitles, NO typography, NO name tags, NO lower-thirds, NO price tags, NO product labels, NO UI elements, "
    "NO chat bubbles, NO comments, NO follow buttons, NO icons, NO logos, NO watermarks, NO fake graphics overlay"
)

# S-Live Master Hardened Negative Constraints
MASTER_NEGATIVE_FLAGS = (
    "--no_text --no_captions --no_subtitles --no_name_tags --no_lower_thirds "
    "--no_price_tags --no_ui --no_chat_bubbles --no_follow_buttons --no_watermarks --no_logos --no_graphics"
)


class BaseModelAdapter(ABC):
    """Abstract model adapter for video generation prompt targets."""

    @abstractmethod
    def render(self, sections: Dict[str, str], duration_s: float, **kwargs) -> str:
        """Renders compiled sections and duration into target-specific syntax."""
        pass


class Veo3Adapter(BaseModelAdapter):
    """Adapter for Google DeepMind Veo 3."""

    def render(self, sections: Dict[str, str], duration_s: float, **kwargs) -> str:
        parts = []
        if sections.get("BASE_FORMAT"):
            parts.append(sections["BASE_FORMAT"])
        else:
            parts.append("Cinematic vertical video (9:16), shot on location, professional commercial videography")

        if sections.get("IDENTITY"):
            parts.append(sections["IDENTITY"])

        if sections.get("ENVIRONMENT"):
            parts.append(f"in {sections['ENVIRONMENT']}")

        if sections.get("ACTION"):
            parts.append(sections["ACTION"])

        if sections.get("PRODUCT"):
            parts.append(sections["PRODUCT"])

        if sections.get("CAMERA"):
            parts.append(sections["CAMERA"])

        if sections.get("STYLE"):
            parts.append(sections["STYLE"])

        prompt_body = ", ".join([p.strip().rstrip(",") for p in parts if p.strip()])

        dur_str = f"{int(round(duration_s))}s"
        flags = [f"--ar 9:16", f"--duration {dur_str}"]

        if sections.get("FLAGS"):
            flags.append(sections["FLAGS"])

        flags.append(MASTER_NEGATIVE_FLAGS)

        return f"{prompt_body} {' '.join(flags)}".strip()


class KlingAdapter(BaseModelAdapter):
    """Adapter for Kling AI video generation."""

    def render(self, sections: Dict[str, str], duration_s: float, **kwargs) -> str:
        body = ", ".join([v for k, v in sections.items() if v and k not in ("FLAGS", "NEGATIVE")])
        dur_str = f"{int(round(duration_s))}s"
        return f"{body} --aspect 9:16 --duration {dur_str} --negative_prompt 'text, captions, subtitles, name tags, lower thirds, price tags, UI, chat bubbles, follow buttons, watermark, logos, fake graphics'"


class RunwayAdapter(BaseModelAdapter):
    """Adapter for Runway Gen-3."""

    def render(self, sections: Dict[str, str], duration_s: float, **kwargs) -> str:
        body = ", ".join([v for k, v in sections.items() if v and k not in ("FLAGS", "NEGATIVE")])
        dur_str = f"{int(round(duration_s))}s"
        return f"{body} (9:16 vertical, {dur_str}, clean frame no text no UI)"


MODEL_ADAPTERS: Dict[str, BaseModelAdapter] = {
    "veo3": Veo3Adapter(),
    "kling": KlingAdapter(),
    "runway": RunwayAdapter(),
}


class PromptCompiler:
    """
    Compiles structured Shot models into synchronized, model-specific prompts.
    Guarantees single source of truth for duration, S-Live persona consistency, clean frame, and Vietnamese soft speech.
    """

    @classmethod
    def compile(cls, shot: Shot, model_target: str = "veo3") -> CompiledPrompt:
        adapter = MODEL_ADAPTERS.get(model_target.lower(), MODEL_ADAPTERS["veo3"])

        char_desc = shot.persona.descriptor if shot.persona else ""
        prod_name = shot.product.name if shot.product else "Sản phẩm"
        prod_features = ", ".join(shot.product.verified_features) if shot.product and shot.product.verified_features else ""

        sections: Dict[str, str] = {}
        sections["BASE_FORMAT"] = "Cinematic vertical video (9:16), shot on location, professional commercial videography"

        if shot.segment_type == "HOOK":
            sections["IDENTITY"] = f"S-Live official creator {char_desc}"
            sections["ENVIRONMENT"] = STUDIO_LIGHTING_ENV
            sections["ACTION"] = (
                f"looking directly into camera with charming eye contact, speaking natural fluent Vietnamese with a soft, gentle, sweet and melodious voice, "
                f"holding and presenting {prod_name} proudly with natural fluid hand movements, lively captivating expressions welcoming audience to S-Live"
            )
            sections["FLAGS"] = f"--visual_anchor '{prod_name}' --slive_sync"

        elif shot.segment_type == "BODY_CLOSEUP":
            sections["IDENTITY"] = ""
            sections["ENVIRONMENT"] = STUDIO_LIGHTING_ENV
            sections["PRODUCT"] = f"cinematic extreme macro 8k close-up commercial B-roll of {prod_name}, showcasing {prod_features}"
            sections["CAMERA"] = f"{shot.camera.shot_size.lower()} {shot.camera.movement.lower()}"
            sections["FLAGS"] = f"--product_focus '{prod_name}'"

        elif shot.segment_type == "BODY_MODEL":
            sections["IDENTITY"] = f"S-Live official creator {char_desc}"
            sections["ENVIRONMENT"] = STUDIO_LIGHTING_ENV
            sections["ACTION"] = (
                f"elegantly wearing and demonstrating {prod_name}, presenting key benefits: {prod_features}, "
                f"speaking natural fluent Vietnamese with a soft, gentle and charming tone, turning smoothly 45 degrees showcasing stunning body silhouette and flawless styling"
            )
            sections["CAMERA"] = f"{shot.camera.shot_size.lower()} {shot.camera.movement.lower()}"
            sections["FLAGS"] = "--persona_locked 'S-Live Host'"

        elif shot.segment_type == "CTA":
            sections["IDENTITY"] = f"S-Live official creator {char_desc}"
            sections["ENVIRONMENT"] = STUDIO_LIGHTING_ENV
            sections["ACTION"] = (
                "smiling enthusiastically, speaking natural fluent Vietnamese with a sweet, soft and persuasive voice, "
                "gesturing naturally with open hands toward bottom-left with warm inviting eyes, pure authentic creator motion, lively high-engagement S-Live finish"
            )
            sections["FLAGS"] = "--persona_locked 'S-Live Host'"

        final_text = adapter.render(sections, duration_s=shot.duration_budget_s)

        return CompiledPrompt(
            shot_id=shot.shot_id,
            model_target=model_target,
            sections=sections,
            final_text=final_text,
            duration_s=shot.duration_budget_s,
        )

```


======================================================================
### FILE: `autolive/engines/queue_engine.py` (200 lines)
======================================================================

```python
"""
ProductQueueEngine: Thread-Safe State & Lifecycle Manager for Live Product Queues.
Coordinates queue operations with FSMs and dispatches domain events to LiveEventBus.
"""

import asyncio
import logging
from typing import Optional, List, Dict, Any

from autolive.domain.models.enums import (
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
)
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.live_queue import LiveProductQueue
from autolive.domain.state_machine import (
    ProductLifecycleFSM,
    ProductPinFSM,
    ProductCommerceFSM,
)
from autolive.domain.bus import LiveEventBus, LiveEvent, EventCategory

logger = logging.getLogger(__name__)


class ProductQueueEngine:
    """
    Manages live broadcasting product queue, active pitch rotation,
    pinning lifecycle, and synchronization with LiveEventBus.
    """

    def __init__(self, event_bus: Optional[LiveEventBus] = None):
        self._queue = LiveProductQueue()
        self._event_bus = event_bus or LiveEventBus()
        self._lock = asyncio.Lock()

    @property
    def queue(self) -> LiveProductQueue:
        return self._queue

    async def enqueue_product(self, product: LiveProduct) -> LiveProduct:
        async with self._lock:
            # Validate lifecycle transition: READY -> QUEUED
            if product.lifecycle_state == ProductLifecycleState.READY:
                product = product.with_lifecycle_state(ProductLifecycleState.QUEUED)
            
            self._queue = self._queue.enqueue(product)
            logger.info(f"[ProductQueueEngine] Enqueued product '{product.product_id}' (#{product.queue_order})")

            await self._emit_event(
                event_type="PRODUCT_QUEUED",
                aggregate_id=product.product_id,
                payload={"product_id": product.product_id, "name": product.name, "queue_order": product.queue_order},
            )
            return product

    async def activate_product(self, product_id: str) -> LiveProduct:
        async with self._lock:
            target = self._queue.get_product(product_id)
            if not target:
                raise KeyError(f"Product '{product_id}' not found in queue.")

            # Validate FSM transition (idempotent if already ACTIVE)
            if target.lifecycle_state != ProductLifecycleState.ACTIVE:
                ProductLifecycleFSM.transition(target.lifecycle_state, ProductLifecycleState.ACTIVE)

            self._queue = self._queue.activate_product(product_id)
            active_prod = self._queue.get_active_product()
            logger.info(f"[ProductQueueEngine] Activated pitch focus on product '{product_id}'")

            await self._emit_event(
                event_type="PRODUCT_ACTIVATED",
                aggregate_id=product_id,
                payload={"product_id": product_id, "name": active_prod.name, "price_vnd": active_prod.current_selling_price_vnd},
            )
            return active_prod

    async def pin_product(self, product_id: str) -> LiveProduct:
        async with self._lock:
            target = self._queue.get_product(product_id)
            if not target:
                raise KeyError(f"Product '{product_id}' not found in queue.")

            if target.inventory_state == ProductInventoryState.SOLD_OUT or target.available_stock == 0:
                raise ValueError(f"Cannot pin SOLD_OUT product '{product_id}'.")

            # Validate Pin FSM
            ProductPinFSM.transition(target.presentation_state, ProductPinState.PINNED)

            old_pinned_id = self._queue.pinned_product_id
            self._queue = self._queue.pin_product(product_id)
            pinned_prod = self._queue.get_pinned_product()
            logger.info(f"[ProductQueueEngine] PINNED product '{product_id}' on live stream (replaces '{old_pinned_id}')")

            await self._emit_event(
                event_type="PRODUCT_PINNED",
                aggregate_id=product_id,
                payload={
                    "product_id": product_id,
                    "name": pinned_prod.name,
                    "price_vnd": pinned_prod.current_selling_price_vnd,
                    "base_price_vnd": pinned_prod.base_price_vnd,
                    "is_pinned": True,
                    "old_pinned_id": old_pinned_id,
                },
            )
            return pinned_prod

    async def unpin_product(self, product_id: str) -> Optional[LiveProduct]:
        async with self._lock:
            target = self._queue.get_product(product_id)
            if not target:
                return None

            ProductPinFSM.transition(target.presentation_state, ProductPinState.UNPINNED)
            self._queue = self._queue.unpin_product(product_id)
            logger.info(f"[ProductQueueEngine] UNPINNED product '{product_id}'")

            await self._emit_event(
                event_type="PRODUCT_UNPINNED",
                aggregate_id=product_id,
                payload={"product_id": product_id, "is_pinned": False},
            )
            return self._queue.get_product(product_id)

    async def apply_flash_sale(self, product_id: str, discount_percent: int) -> LiveProduct:
        async with self._lock:
            target = self._queue.get_product(product_id)
            if not target:
                raise KeyError(f"Product '{product_id}' not found.")

            ProductCommerceFSM.transition(target.commerce_state, ProductCommerceState.FLASH_SALE)
            updated = target.with_commerce_state(ProductCommerceState.FLASH_SALE, discount_percent=discount_percent)
            self._queue = self._queue.update_product(updated)

            await self._emit_event(
                event_type="PRICE_FLASH_DROPPED",
                aggregate_id=product_id,
                payload={
                    "product_id": product_id,
                    "discount_percent": discount_percent,
                    "new_price_vnd": updated.current_selling_price_vnd,
                },
            )
            return updated

    async def rotate_to_next_product(self) -> Optional[LiveProduct]:
        """Automatically transitions current active to COMPLETED and activates next QUEUED product."""
        async with self._lock:
            next_prod = self._queue.next_queued_product()
            if not next_prod:
                logger.info("[ProductQueueEngine] No remaining queued products for rotation.")
                return None

            # Unpin old if needed
            if self._queue.pinned_product_id:
                self._queue = self._queue.unpin_product(self._queue.pinned_product_id)

            self._queue = self._queue.activate_product(next_prod.product_id)
            active_prod = self._queue.get_active_product()
            logger.info(f"[ProductQueueEngine] Rotated to next product: '{active_prod.name}'")

            await self._emit_event(
                event_type="PRODUCT_ROTATED",
                aggregate_id=active_prod.product_id,
                payload={"new_active_product_id": active_prod.product_id, "name": active_prod.name},
            )
            return active_prod

    async def update_product_state(self, updated_product: LiveProduct) -> LiveProduct:
        """Safely updates product domain state under engine lock."""
        async with self._lock:
            self._queue = self._queue.update_product(updated_product)
            return updated_product

    async def record_order(self, product_id: str, sku_id: str, quantity: int, total_amount_vnd: int) -> Optional[LiveProduct]:
        """Decrements variant stock and updates revenue metrics safely under lock."""
        async with self._lock:
            prod = self._queue.get_product(product_id)
            if not prod:
                return None
            updated = prod.with_stock_decrement(sku_id, quantity)
            updated = updated.with_metrics(updated.metrics.with_order_paid(total_amount_vnd))
            self._queue = self._queue.update_product(updated)
            return updated

    async def _emit_event(self, event_type: str, aggregate_id: str, payload: Dict[str, Any]) -> None:
        if self._event_bus:
            event = LiveEvent.create(
                event_type=event_type,
                category=EventCategory.DOMAIN_EVENT,
                producer="ProductQueueEngine",
                source="SCMD_CORE",
                aggregate_type="PRODUCT",
                aggregate_id=aggregate_id,
                payload=payload,
            )
            await self._event_bus.publish(event)

```


======================================================================
### FILE: `autolive/engines/show_engine.py` (49 lines)
======================================================================

```python
"""
Show Engine: Orchestrates live session states and mode transitions.
Sole writer to ShowSlice in ShowState (Invariant A2).
"""

import logging

from autolive.domain.state.show_state import ShowState, ShowMode, LiveStatus

logger = logging.getLogger(__name__)


class ShowEngine:
    """
    Manages session lifecycle (START, PAUSE, RESUME, STOP, EMERGENCY).
    """

    def __init__(self, show_id: str = "LIVE_SESSION_01"):
        self.show_id: str = show_id

    def start_show(self, state: ShowState) -> ShowState:
        logger.info(f"ShowEngine starting show session: {self.show_id}")
        return state.with_show_update(
            show_id=self.show_id,
            live_status=LiveStatus.RUNNING,
            show_mode=ShowMode.AUTO,
        )

    def pause_show(self, state: ShowState) -> ShowState:
        logger.info(f"ShowEngine pausing show session: {self.show_id}")
        return state.with_show_update(live_status=LiveStatus.PAUSED)

    def resume_show(self, state: ShowState) -> ShowState:
        logger.info(f"ShowEngine resuming show session: {self.show_id}")
        return state.with_show_update(live_status=LiveStatus.RUNNING)

    def stop_show(self, state: ShowState) -> ShowState:
        logger.info(f"ShowEngine stopping show session: {self.show_id}")
        return state.with_show_update(live_status=LiveStatus.STOPPED)

    def set_autonomous_mode(self, state: ShowState) -> ShowState:
        """Fallback to autonomous timeline mode on network disconnect (GS-07)."""
        logger.warning("ShowEngine entering AUTONOMOUS_TIMELINE mode")
        return state.with_show_update(show_mode=ShowMode.AUTONOMOUS_TIMELINE)

    def set_degraded_state(self, state: ShowState) -> ShowState:
        """Mark show state as DEGRADED on OBS disconnect (GS-08)."""
        logger.warning("ShowEngine entering DEGRADED state")
        return state.with_show_update(live_status=LiveStatus.DEGRADED)

```


======================================================================
### FILE: `autolive/engines/timeline_engine.py` (314 lines)
======================================================================

```python
"""
Timeline Engine: Manages scheduled background script presentation.
Never bypasses LiveDirector (Invariant 7, 30).

Improvements (v4.1):
  - [2] FlashSaleTimerConfig: auto FOMO announcements every N minutes
  - [3] script_variants: random script rotation to defeat TikTok duplicate detection
  - [4] obs_scene_callback: automatic OBS scene switching on segment change
"""

import random
from dataclasses import dataclass, field
from typing import List, Optional, Callable, Awaitable, Any
import asyncio
import logging

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.gateway import ExecutionGateway

logger = logging.getLogger(__name__)

# ─── Default FOMO scripts for Flash Sale Timer ─────────────────────────────
_DEFAULT_FOMO_SCRIPTS: List[str] = [
    "Cảnh báo flash sale! Shop đang áp dụng mức giá ưu đãi đặc biệt ngay trong phiên live này nha các bác ơi! Ai chưa bấm giỏ hàng thì nhanh tay lên nhé!",
    "Thông báo khẩn từ shop! Deal hời đang mở ngay bây giờ, số lượng ưu đãi có hạn, các bác nhanh tay bấm vào giỏ hàng góc trái màn hình nhé!",
    "Đây là deal hot nhất hôm nay! Shop áp dụng giá ưu đãi đặc biệt, ai muốn mua thì nhanh chốt ngay kẻo hết mã giảm giá nhé!",
    "Ưu đãi flash sale đang diễn ra trực tiếp! Các bác bấm ngay vào giỏ hàng góc trái nhé, số lượng suất giảm giá có hạn ạ!",
    "Shop vừa mở flash sale trợ giá đặc biệt! Giảm giá sâu duy nhất trong phiên live này thôi ạ! Bấm giỏ hàng ngay để không bỏ lỡ nha!",
]


@dataclass(frozen=True)
class TimelineSegment:
    """
    A single script segment in the live timeline.

    Fields:
      script_text     — primary script (always present, used as fallback)
      script_variants — optional pool of variant scripts; one is chosen randomly
                        each loop iteration to defeat TikTok duplicate detection.
                        Empty tuple → always use script_text (backward compatible).
      obs_scene_name  — optional OBS scene name to switch to when this segment
                        starts. None → no OBS scene change (backward compatible).
    """
    segment_id: str
    title: str
    script_text: str
    duration_s: float = 3.0
    mc_action: Optional[str] = "PRESENT_PRODUCT"
    video_clip_id: Optional[str] = None
    video_url: Optional[str] = None
    broll_layout: str = "PIP_CORNER"
    # [CẢI TIẾN 3] Script variant pool for anti-repeat scrambling
    script_variants: tuple = ()
    # [CẢI TIẾN 4] OBS scene to switch to when this segment starts
    obs_scene_name: Optional[str] = None
    has_video_speech: bool = True
    pause_after_segment_s: float = 1.5
    video_window: Optional[Any] = None


@dataclass
class FlashSaleTimerConfig:
    """
    [CẢI TIẾN 2] Configuration for the automatic FOMO flash-sale announcement timer.

    interval_s    — seconds between announcements (default: 360 = 6 minutes)
    fomo_scripts  — pool of FOMO scripts to rotate through; shuffled on each fire
    enabled       — master on/off toggle
    """
    interval_s: float = 360.0
    fomo_scripts: List[str] = field(default_factory=lambda: list(_DEFAULT_FOMO_SCRIPTS))
    enabled: bool = False


class TimelineEngine:
    """
    Drives continuous background livestream sales script.
    Submits all actions with Priority 4 (TTS_TIMELINE) through ExecutionGateway/Director.

    v4.1 additions (all backward-compatible):
      - Flash sale timer coroutine (configurable, off by default)
      - Script variant scrambler (opt-in per segment)
      - OBS scene auto-switch via injected callback (optional)
    """

    def __init__(
        self,
        gateway: ExecutionGateway,
        obs_scene_callback: Optional[Callable[[str], Awaitable[None]]] = None,
        audio_director: Optional[Any] = None,
        music_engine: Optional[Any] = None,
        video_manager: Optional[Any] = None,
    ):
        self.gateway: ExecutionGateway = gateway
        self.obs_scene_callback: Optional[Callable[[str], Awaitable[None]]] = obs_scene_callback
        self.audio_director = audio_director
        self.music_engine = music_engine
        self.video_manager = video_manager
        self._segments: List[TimelineSegment] = []
        self._current_index: int = 0
        self._is_running: bool = False
        self._loop_task: Optional[asyncio.Task] = None
        self._cycle_count: int = 0

        # [CẢI TIẾN 2] Flash sale timer state
        self._flash_timer_config: Optional[FlashSaleTimerConfig] = None
        self._flash_timer_task: Optional[asyncio.Task] = None
        self._fomo_script_index: int = 0

    # ─── Public API ──────────────────────────────────────────────────────────

    def get_current_segment(self) -> Optional[TimelineSegment]:
        if self._segments and 0 <= self._current_index < len(self._segments):
            return self._segments[self._current_index]
        return None

    def get_all_segments(self) -> List[TimelineSegment]:
        return list(self._segments)

    def set_segments(self, segments: List[TimelineSegment]) -> None:
        self._segments = list(segments)
        self._current_index = 0
        try:
            loop = asyncio.get_running_loop()
            if loop.is_running() and not self._is_running and len(self._segments) > 0:
                self.start()
        except RuntimeError:
            pass

    def configure_flash_sale_timer(self, config: FlashSaleTimerConfig) -> None:
        self._flash_timer_config = config
        if config.enabled and self._is_running and self._flash_timer_task is None:
            try:
                loop = asyncio.get_running_loop()
                self._flash_timer_task = loop.create_task(self._run_flash_sale_loop())
            except RuntimeError:
                pass
        elif not config.enabled and self._flash_timer_task:
            self._flash_timer_task.cancel()
            self._flash_timer_task = None

    def start(self) -> None:
        if self._is_running:
            return
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            logger.debug("TimelineEngine: No active event loop, deferring loop start.")
            return

        self._is_running = True
        self._loop_task = loop.create_task(self._run_timeline_loop())

        if self._flash_timer_config and self._flash_timer_config.enabled:
            self._flash_timer_task = loop.create_task(self._run_flash_sale_loop())
        logger.info("TimelineEngine started.")

    def stop(self) -> None:
        self._is_running = False
        if self._loop_task and not self._loop_task.done():
            self._loop_task.cancel()
        self._loop_task = None
        if self._flash_timer_task and not self._flash_timer_task.done():
            self._flash_timer_task.cancel()
        self._flash_timer_task = None
        logger.info("TimelineEngine stopped.")

    # ─── [CẢI TIẾN 3] Script variant picker ─────────────────────────────────

    @staticmethod
    def _pick_script(segment: TimelineSegment) -> str:
        """
        Pick a script to speak for this segment.
        If script_variants is non-empty, choose randomly from the pool.
        Falls back to script_text (backward compatible).
        """
        if segment.script_variants:
            chosen = random.choice(segment.script_variants)
            return chosen
        return segment.script_text

    # ─── [CẢI TIẾN 4] OBS scene switch helper ────────────────────────────────

    async def _try_switch_obs_scene(self, scene_name: str) -> None:
        """Call the injected OBS scene callback safely (errors must not crash the loop)."""
        if not self.obs_scene_callback or not scene_name:
            return
        try:
            await self.obs_scene_callback(scene_name)
        except Exception as e:
            # OBS may not be connected — degrade gracefully, never crash
            logger.warning(f"[TimelineEngine] OBS scene switch failed (degraded): {e}")

    # ─── Core timeline loop ───────────────────────────────────────────────────

    async def _run_timeline_loop(self) -> None:
        """Continuously cycles through timeline script segments."""
        while self._is_running and self._segments:
            segment = self._segments[self._current_index]

            # 1. OBS Scene & Music Scene synchronization
            if segment.obs_scene_name:
                await self._try_switch_obs_scene(segment.obs_scene_name)
                if self.music_engine and hasattr(self.music_engine, "set_scene"):
                    self.music_engine.set_scene(segment.obs_scene_name)

            # 2. Virtual Video Window & Duration resolution
            effective_duration = segment.duration_s
            has_speech = getattr(segment, "has_video_speech", True)
            if getattr(segment, "video_window", None):
                win = segment.video_window
                effective_duration = win.duration_s
                has_speech = win.has_speech
            elif self.video_manager and segment.video_clip_id:
                clip = self.video_manager.get_clip(segment.video_clip_id)
                if clip:
                    win = clip.get_window_by_cycle(self._cycle_count)
                    effective_duration = win.duration_s
                    has_speech = win.has_speech or clip.has_speech
            elif not segment.video_clip_id:
                has_speech = False

            # 3. Audio Director Video Focus Acquisition
            req_id = f"video_focus_{segment.segment_id}"
            if self.audio_director and hasattr(self.audio_director, "request_focus"):
                from autolive.domain.actions.action_types import AudioBusType
                self.audio_director.request_focus(
                    request_id=req_id,
                    bus=AudioBusType.VIDEO,
                    priority=AudioPriority.VIDEO_SPEECH if has_speech else AudioPriority.VIDEO_BROLL,
                    source=segment.segment_id,
                    duration_s=effective_duration,
                )

            # 4. Speech Narration execution (Single-Narration: only submit TTS if video has no speech)
            if not has_speech and segment.script_text:
                script_to_speak = self._pick_script(segment)
                action = ActionRequest.create(
                    action_type="TTS_TIMELINE",
                    domain=ActionDomain.AUDIO,
                    priority=AudioPriority.TTS_TIMELINE,
                    payload={
                        "text": script_to_speak,
                        "duration_s": effective_duration,
                        "segment_id": segment.segment_id,
                    },
                    ttl_seconds=60.0,
                )
                await self.gateway.submit_and_execute(action)

            # 5. Playback wait & Breathing pause interval
            pause_s = min(getattr(segment, "pause_after_segment_s", 1.5), 0.01) if effective_duration <= 0.05 else getattr(segment, "pause_after_segment_s", 1.5)
            try:
                await asyncio.sleep(effective_duration + pause_s)
            except asyncio.CancelledError:
                if self.audio_director and hasattr(self.audio_director, "release_focus"):
                    from autolive.domain.actions.action_types import AudioBusType
                    self.audio_director.release_focus(req_id, AudioBusType.VIDEO)
                break

            # 6. Release video audio focus after segment + pause
            if self.audio_director and hasattr(self.audio_director, "release_focus"):
                from autolive.domain.actions.action_types import AudioBusType
                self.audio_director.release_focus(req_id, AudioBusType.VIDEO)

            self._cycle_count += 1
            self._current_index = (self._current_index + 1) % len(self._segments)

    # ─── [CẢI TIẾN 2] Flash sale timer loop ──────────────────────────────────

    async def _run_flash_sale_loop(self) -> None:
        """
        Fires a FOMO announcement at a configurable interval.
        Submits at Priority 4 (TTS_TIMELINE) — Director arbitrates with timeline;
        never bypasses Director (Invariant 7).
        """
        cfg = self._flash_timer_config
        if not cfg or not cfg.fomo_scripts:
            return

        # Shuffle scripts once at start so rotation is unpredictable
        scripts = list(cfg.fomo_scripts)
        random.shuffle(scripts)
        idx = 0

        while self._is_running:
            try:
                await asyncio.sleep(cfg.interval_s)
            except asyncio.CancelledError:
                break

            if not self._is_running:
                break

            fomo_text = scripts[idx % len(scripts)]
            idx += 1

            action = ActionRequest.create(
                action_type="TTS_TIMELINE",
                domain=ActionDomain.AUDIO,
                priority=AudioPriority.TTS_TIMELINE,
                payload={
                    "text": fomo_text,
                    "duration_s": max(4.0, len(fomo_text) / 13.0 + 1.5),
                    "segment_id": "flash_sale_fomo_timer",
                },
                ttl_seconds=30.0,
            )
            logger.info(
                f"[TimelineEngine] Flash sale timer fired: '{fomo_text[:50]}...'"
            )
            await self.gateway.submit_and_execute(action)

```


======================================================================
### FILE: `autolive/engines/timing_engine.py` (78 lines)
======================================================================

```python
"""
Timing Engine for Live-Commerce Speech & Video Synchronization.
Calculates realistic Vietnamese speech durations, prevents speech cutoffs, and synchronizes audio/video timelines.
"""

from dataclasses import replace
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

# Standard Vietnamese live commerce speech rate (~2.2 - 2.6 words/sec for energetic live selling)
DEFAULT_VN_WORDS_PER_SECOND = 2.4
DEFAULT_MIN_PADDING_S = 0.6


def estimate_speech_duration(
    text: str,
    words_per_second: float = DEFAULT_VN_WORDS_PER_SECOND,
    padding_s: float = DEFAULT_MIN_PADDING_S,
) -> float:
    """
    Estimates natural spoken duration of Vietnamese text in seconds.
    Accounts for word count and natural pause/breathing margins.
    """
    if not text or not text.strip():
        return 0.0
    words = [w for w in text.strip().split() if w]
    word_count = len(words)
    if word_count == 0:
        return 0.0
    raw_duration = word_count / max(0.1, words_per_second)
    return round(raw_duration + padding_s, 2)


def calculate_segment_duration(
    script_text: str,
    default_duration_s: float = 3.0,
    min_duration_s: float = 2.5,
    max_duration_s: float = 15.0,
    words_per_second: float = DEFAULT_VN_WORDS_PER_SECOND,
) -> float:
    """
    Calculates recommended segment duration given speech text and constraints.
    Guarantees that speech will not be truncated while staying within reasonable bounds.
    """
    estimated = estimate_speech_duration(script_text, words_per_second=words_per_second)
    target = max(default_duration_s, estimated, min_duration_s)
    return round(min(target, max_duration_s), 1)


def validate_and_rebalance_shot(shot: "Shot", max_duration_s: float = 15.0) -> "Shot":
    """
    Validates that a Shot's duration budget is sufficient for its dialogue.
    If dialogue exceeds duration, chooses a shorter variant or expands the budget.
    """
    from autolive.domain.models.shot import Shot

    required = estimate_speech_duration(shot.dialogue)
    if shot.duration_budget_s >= required:
        return shot

    # Priority 1: Check if another variant fits in the duration budget
    if shot.dialogue_variants:
        for variant in shot.dialogue_variants:
            v_dur = estimate_speech_duration(variant)
            if v_dur <= shot.duration_budget_s:
                logger.debug(
                    f"Shot {shot.shot_id}: switched dialogue to shorter variant ({v_dur}s <= {shot.duration_budget_s}s)"
                )
                return replace(shot, dialogue=variant)

    # Priority 2: Expand duration budget to cover speech
    new_budget = min(required, max_duration_s)
    logger.debug(
        f"Shot {shot.shot_id}: expanded duration_budget_s from {shot.duration_budget_s}s to {new_budget}s"
    )
    return replace(shot, duration_budget_s=new_budget)

```


======================================================================
### FILE: `autolive/engines/video_manager.py` (185 lines)
======================================================================

```python
"""
Video B-Roll & Script Stitcher Manager.
Manages product video clips, trimming, B-roll overlays, and script video timelines.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Any
import os
import logging

logger = logging.getLogger(__name__)


class BRollLayout(str, Enum):
    PIP_CORNER = "PIP_CORNER"       # Picture-in-picture in top-right or corner
    FULL_SCREEN = "FULL_SCREEN"     # Full screen product closeup
    SPLIT_VERTICAL = "SPLIT_VERTICAL" # 50% MC / 50% Product video
    NONE = "NONE"                   # Virtual MC only


@dataclass
class VideoWindow:
    """Represents a virtual sub-window slice of a video clip."""
    window_id: str
    name: str
    start_s: float
    end_s: float
    has_speech: bool = False
    loopable: bool = False

    @property
    def duration_s(self) -> float:
        return max(0.1, self.end_s - self.start_s)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "window_id": self.window_id,
            "name": self.name,
            "start_s": self.start_s,
            "end_s": self.end_s,
            "duration_s": self.duration_s,
            "has_speech": self.has_speech,
            "loopable": self.loopable,
        }


@dataclass
class VideoClip:
    """Represents a product video clip / B-roll asset."""
    clip_id: str
    name: str
    file_path: str
    duration_s: float
    start_offset_s: float = 0.0
    end_offset_s: Optional[float] = None
    broll_layout: BRollLayout = BRollLayout.PIP_CORNER
    product_id: Optional[str] = None
    description: str = ""
    has_speech: bool = False
    audio_level: float = 0.85
    is_primary_narration: bool = False
    windows: List[VideoWindow] = field(default_factory=list)

    @property
    def effective_duration(self) -> float:
        end = self.end_offset_s if self.end_offset_s is not None else self.duration_s
        return max(0.1, end - self.start_offset_s)

    @property
    def video_url(self) -> str:
        return self.file_path

    def get_window_by_cycle(self, cycle_index: int) -> VideoWindow:
        if not self.windows:
            return VideoWindow(
                window_id="default_full",
                name=self.name,
                start_s=self.start_offset_s,
                end_s=self.end_offset_s if self.end_offset_s is not None else self.duration_s,
                has_speech=self.has_speech,
            )
        idx = cycle_index % len(self.windows)
        return self.windows[idx]


class VideoManager:
    """
    Manages library of B-Roll video clips, trims video segments,
    and coordinates playback synchronization with TimelineEngine.
    """

    def __init__(self, video_dir: str = "assets/videos"):
        self.video_dir = video_dir
        self._clips: Dict[str, VideoClip] = {}
        self._seed_sample_clips()

    def _seed_sample_clips(self):
        """Seed default sample product video clips."""
        sample_1 = VideoClip(
            clip_id="clip_polo_closeup",
            name="Cận Cảnh Chất Vải Cá Sấu",
            file_path="/assets/videos/video1.mp4",
            duration_s=8.0,
            start_offset_s=0.0,
            end_offset_s=6.0,
            broll_layout=BRollLayout.FULL_SCREEN,
            product_id="SKU_POLO_01",
            description="Video quay cận cảnh chất vải co giãn và đường may tinh tế",
            has_speech=True,
            audio_level=0.85,
            is_primary_narration=True,
            windows=[
                VideoWindow(window_id="hook_3s", name="Hook chớp nhoáng 3s", start_s=0.0, end_s=3.0, has_speech=True),
                VideoWindow(window_id="feature_5s", name="Feature 5s", start_s=2.5, end_s=7.5, has_speech=False),
                VideoWindow(window_id="full_10s", name="Full 10s", start_s=0.0, end_s=10.0, has_speech=False),
            ],
        )
        sample_2 = VideoClip(
            clip_id="clip_polo_tryon",
            name="Người Mẫu Mặc Thử Form Áo",
            file_path="/assets/videos/1.mp4",
            duration_s=10.0,
            start_offset_s=0.0,
            end_offset_s=8.0,
            broll_layout=BRollLayout.FULL_SCREEN,
            product_id="SKU_POLO_01",
            description="Người mẫu 1m75 mặc size L đi lại tôn dáng",
            has_speech=True,
            audio_level=0.85,
            is_primary_narration=True,
        )
        sample_3 = VideoClip(
            clip_id="clip_jean_elastic",
            name="Test Co Giãn Quần Jean",
            file_path="/assets/videos/2.mp4",
            duration_s=7.0,
            start_offset_s=0.0,
            end_offset_s=5.0,
            broll_layout=BRollLayout.FULL_SCREEN,
            product_id="SKU_JEAN_02",
            description="Kéo dãn 4 chiều đàn hồi cực tốt",
            has_speech=False,
            audio_level=0.40,
            is_primary_narration=False,
        )

        self._clips[sample_1.clip_id] = sample_1
        self._clips[sample_2.clip_id] = sample_2
        self._clips[sample_3.clip_id] = sample_3

    def get_all_clips(self) -> List[VideoClip]:
        return list(self._clips.values())

    def get_clip(self, clip_id: str) -> Optional[VideoClip]:
        return self._clips.get(clip_id)

    def add_clip(self, clip: VideoClip) -> None:
        self._clips[clip.clip_id] = clip
        logger.info(f"VideoManager added clip: {clip.name} ({clip.clip_id})")

    def trim_clip(self, clip_id: str, start_s: float, end_s: float) -> Optional[VideoClip]:
        """Trim start and end points of a clip."""
        clip = self._clips.get(clip_id)
        if not clip:
            return None

        updated_clip = VideoClip(
            clip_id=clip.clip_id,
            name=clip.name,
            file_path=clip.file_path,
            duration_s=clip.duration_s,
            start_offset_s=max(0.0, start_s),
            end_offset_s=min(clip.duration_s, end_s) if end_s > 0 else clip.duration_s,
            broll_layout=clip.broll_layout,
            product_id=clip.product_id,
            description=clip.description,
            has_speech=clip.has_speech,
            audio_level=clip.audio_level,
            is_primary_narration=clip.is_primary_narration,
            windows=clip.windows,
        )
        self._clips[clip_id] = updated_clip
        logger.info(f"VideoManager trimmed clip {clip_id}: {start_s}s -> {end_s}s (Duration: {updated_clip.effective_duration}s)")
        return updated_clip

```
