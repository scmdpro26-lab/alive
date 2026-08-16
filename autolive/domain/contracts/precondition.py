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
