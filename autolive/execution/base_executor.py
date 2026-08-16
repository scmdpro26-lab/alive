"""
Base Executor Protocol and Abstract Base Class for Actuator Executors.
"""

from abc import ABC, abstractmethod
from typing import Optional, Callable
import logging

from autolive.domain.actions.action_types import ActionDomain
from autolive.domain.actions.action_request import ActionRequest

logger = logging.getLogger(__name__)

CompletionCallback = Callable[[str, ActionDomain], None]


class BaseExecutor(ABC):
    """
    Abstract Base Class for Actuator Executors (Audio, MC, OBS, Scene, UI).
    Executors decide HOW an admitted ActionRequest is physically executed.
    """

    def __init__(self, domain: ActionDomain):
        self.domain: ActionDomain = domain
        self._current_action: Optional[ActionRequest] = None
        self._on_complete_callback: Optional[CompletionCallback] = None

    def set_completion_callback(self, callback: CompletionCallback) -> None:
        """Register callback invoked when execution completes."""
        self._on_complete_callback = callback

    @property
    def current_action(self) -> Optional[ActionRequest]:
        return self._current_action

    @property
    def is_busy(self) -> bool:
        return self._current_action is not None

    @abstractmethod
    async def execute(self, action: ActionRequest) -> bool:
        """
        Start executing the action on the actuator.
        Returns True if successfully started, False if failed.
        """
        pass

    @abstractmethod
    async def interrupt(self, action_id: str) -> bool:
        """
        Interrupt/pause the currently executing action.
        Returns True if interrupted successfully.
        """
        pass

    @abstractmethod
    async def cancel(self, action_id: str) -> bool:
        """
        Abort/cancel the action immediately.
        """
        pass

    def notify_complete(self, action_id: str) -> None:
        """Notify gateway and director that execution has completed."""
        if self._current_action and self._current_action.action_id == action_id:
            self._current_action = None
        if self._on_complete_callback:
            self._on_complete_callback(action_id, self.domain)
