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
