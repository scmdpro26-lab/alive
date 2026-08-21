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
