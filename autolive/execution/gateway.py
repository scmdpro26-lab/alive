"""
Execution Gateway: Dispatches arbitrated ActionDecisions to concrete Executors.
Maintains decoupling between LiveDirector (arbitration) and Executors (physical execution).
"""

from typing import Callable, Dict, Optional
import logging

from autolive.domain.actions.action_types import (
    ActionDomain,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.action_decision import ActionDecision
from autolive.domain.state.show_state import ShowState
from autolive.director.director import LiveDirector
from autolive.execution.base_executor import BaseExecutor

logger = logging.getLogger(__name__)

StateProvider = Callable[[], Optional[ShowState]]


class ExecutionGateway:
    """
    Execution Gateway (Invariant 4, 24).
    Receives approved ActionDecisions from Director, coordinates executor interrupts/starts,
    and closes the loop by feeding completion events back to LiveDirector.
    """

    def __init__(self, director: LiveDirector, state_provider: Optional[StateProvider] = None):
        self.director: LiveDirector = director
        self.state_provider: Optional[StateProvider] = state_provider
        self._executors: Dict[ActionDomain, BaseExecutor] = {}

    def register_executor(self, executor: BaseExecutor) -> None:
        """Register a domain executor and wire its completion callback."""
        domain = executor.domain
        self._executors[domain] = executor
        executor.set_completion_callback(self._on_executor_complete)
        logger.info(f"Registered executor for domain '{domain.value}'")

    def get_executor(self, domain: ActionDomain) -> Optional[BaseExecutor]:
        return self._executors.get(domain)

    async def submit_and_execute(
        self,
        action: ActionRequest,
        priority_bypass: bool = False,
    ) -> ActionDecision:
        """
        Convenience flow: Submits action to Director, and if approved, dispatches to executor.
        """
        state = self.state_provider() if self.state_provider else None
        decision = self.director.request_action(action, priority_bypass=priority_bypass, state=state)
        await self.dispatch_decision(decision, action)
        return decision

    async def dispatch_decision(
        self,
        decision: ActionDecision,
        action: ActionRequest,
    ) -> bool:
        """
        Route ActionDecision to appropriate executor.
        """
        domain = action.domain
        executor = self._executors.get(domain)
        if not executor:
            logger.error(f"No executor registered for domain '{domain.value}'")
            return False

        if decision.verdict == ActionVerdict.EXECUTE_NOW:
            logger.debug(f"Gateway executing action {action.action_id} on {domain.value}")
            try:
                success = await executor.execute(action)
            except Exception as e:
                logger.error(f"Executor crashed on action {action.action_id} ({domain.value}): {e}", exc_info=True)
                success = False

            if not success:
                logger.warning(f"Executor failed to execute action {action.action_id} on {domain.value}")
                if action.lifecycle_state != ActionLifecycleState.FAILED:
                    action.transition_to(ActionLifecycleState.FAILED)
                state = self.state_provider() if self.state_provider else None
                self.director.notify_action_complete(action.action_id, domain, state=state)
            return success

        elif decision.verdict == ActionVerdict.INTERRUPT_AND_EXECUTE:
            if decision.interrupted_action_id:
                logger.info(
                    f"Gateway interrupting {decision.interrupted_action_id} to execute {action.action_id} on {domain.value}"
                )
                try:
                    await executor.interrupt(decision.interrupted_action_id)
                except Exception as e:
                    logger.warning(f"Executor interrupt failed for {decision.interrupted_action_id}: {e}")

            try:
                success = await executor.execute(action)
            except Exception as e:
                logger.error(f"Executor crashed on preempting action {action.action_id} ({domain.value}): {e}", exc_info=True)
                success = False

            if not success:
                logger.warning(f"Executor failed to execute preempting action {action.action_id} on {domain.value}")
                if action.lifecycle_state != ActionLifecycleState.FAILED:
                    action.transition_to(ActionLifecycleState.FAILED)
                state = self.state_provider() if self.state_provider else None
                self.director.notify_action_complete(action.action_id, domain, state=state)
            return success

        elif decision.verdict == ActionVerdict.CANCELLED:
            logger.info(f"Gateway cancelling action {action.action_id} on {domain.value}")
            try:
                await executor.cancel(action.action_id)
            except Exception as e:
                logger.warning(f"Executor cancel failed for {action.action_id}: {e}")
            return True

        # QUEUED, REJECTED, EXPIRED do not trigger immediate executor dispatch
        return True

    def _on_executor_complete(self, action_id: str, domain: ActionDomain) -> None:
        """
        Invoked when an executor finishes execution.
        Notifies LiveDirector and immediately launches any resumed action with robust error handling.
        """
        state = self.state_provider() if self.state_provider else None
        next_action = self.director.notify_action_complete(action_id, domain, state=state)

        if next_action:
            executor = self._executors.get(domain)
            if executor:
                logger.info(
                    f"Gateway launching resumed action {next_action.action_id} on domain {domain.value}"
                )
                import asyncio

                async def _run_resumed_action_safely(act: ActionRequest, exec_inst: BaseExecutor):
                    try:
                        success = await exec_inst.execute(act)
                        if not success:
                            logger.warning(f"Resumed action {act.action_id} failed on {domain.value}")
                            if act.lifecycle_state != ActionLifecycleState.FAILED:
                                act.transition_to(ActionLifecycleState.FAILED)
                            curr_state = self.state_provider() if self.state_provider else None
                            self.director.notify_action_complete(act.action_id, domain, state=curr_state)
                    except Exception as exc:
                        logger.error(
                            f"Resumed action {act.action_id} raised unhandled exception on {domain.value}: {exc}",
                            exc_info=True,
                        )
                        if act.lifecycle_state != ActionLifecycleState.FAILED:
                            act.transition_to(ActionLifecycleState.FAILED)
                        curr_state = self.state_provider() if self.state_provider else None
                        self.director.notify_action_complete(act.action_id, domain, state=curr_state)

                asyncio.create_task(_run_resumed_action_safely(next_action, executor))
