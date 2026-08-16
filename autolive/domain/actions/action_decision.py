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
