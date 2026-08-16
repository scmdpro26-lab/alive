"""
Actuator Ownership tracker and Arbitration table.
"""

from typing import Dict, List, Optional
import time
import logging

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest, ActionOwnership

logger = logging.getLogger(__name__)


class ActuatorArbitrator:
    """
    Manages exclusive action ownership per actuator domain (Invariant 8).
    Actuator Domains: AUDIO, MC, OBS, SCENE, UI.
    """

    def __init__(self):
        self._active_actions: Dict[ActionDomain, ActionRequest] = {}
        self._ownership_records: Dict[ActionDomain, ActionOwnership] = {}

    def get_active_action(self, domain: ActionDomain) -> Optional[ActionRequest]:
        return self._active_actions.get(domain)

    def set_active_action(self, action: ActionRequest) -> None:
        """Assign exclusive ownership of an actuator domain to an action."""
        domain = action.domain
        self._active_actions[domain] = action
        self._ownership_records[domain] = ActionOwnership(
            actuator_id=domain.value,
            domain=domain,
            owner_action_id=action.action_id,
            acquired_at=time.time(),
        )
        logger.debug(f"Actuator '{domain.value}' acquired by action '{action.action_id}'")

    def release_active_action(self, domain: ActionDomain, action_id: str) -> Optional[ActionRequest]:
        """Release actuator ownership if currently held by action_id."""
        current = self._active_actions.get(domain)
        if current and current.action_id == action_id:
            released = self._active_actions.pop(domain)
            self._ownership_records.pop(domain, None)
            logger.debug(f"Actuator '{domain.value}' released by action '{action_id}'")
            return released
        return None

    def get_active_owners_snapshot(self) -> Dict[str, str]:
        """Returns snapshot mapping domain name -> active action_id."""
        return {domain.value: action.action_id for domain, action in self._active_actions.items()}

    def clear_all(self) -> List[ActionRequest]:
        """Forcibly release and cancel all active actuator owners."""
        active = list(self._active_actions.values())
        self._active_actions.clear()
        self._ownership_records.clear()
        for act in active:
            try:
                act.transition_to(ActionLifecycleState.CANCELLED)
            except ValueError:
                pass
        return active
