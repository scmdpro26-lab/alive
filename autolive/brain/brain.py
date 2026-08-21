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
