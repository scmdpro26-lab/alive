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
