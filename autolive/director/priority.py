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
