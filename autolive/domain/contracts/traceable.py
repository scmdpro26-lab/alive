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
