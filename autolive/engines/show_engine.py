"""
Show Engine: Orchestrates live session states and mode transitions.
Sole writer to ShowSlice in ShowState (Invariant A2).
"""

import logging

from autolive.domain.state.show_state import ShowState, ShowMode, LiveStatus

logger = logging.getLogger(__name__)


class ShowEngine:
    """
    Manages session lifecycle (START, PAUSE, RESUME, STOP, EMERGENCY).
    """

    def __init__(self, show_id: str = "LIVE_SESSION_01"):
        self.show_id: str = show_id

    def start_show(self, state: ShowState) -> ShowState:
        logger.info(f"ShowEngine starting show session: {self.show_id}")
        return state.with_show_update(
            show_id=self.show_id,
            live_status=LiveStatus.RUNNING,
            show_mode=ShowMode.AUTO,
        )

    def pause_show(self, state: ShowState) -> ShowState:
        logger.info(f"ShowEngine pausing show session: {self.show_id}")
        return state.with_show_update(live_status=LiveStatus.PAUSED)

    def resume_show(self, state: ShowState) -> ShowState:
        logger.info(f"ShowEngine resuming show session: {self.show_id}")
        return state.with_show_update(live_status=LiveStatus.RUNNING)

    def stop_show(self, state: ShowState) -> ShowState:
        logger.info(f"ShowEngine stopping show session: {self.show_id}")
        return state.with_show_update(live_status=LiveStatus.STOPPED)

    def set_autonomous_mode(self, state: ShowState) -> ShowState:
        """Fallback to autonomous timeline mode on network disconnect (GS-07)."""
        logger.warning("ShowEngine entering AUTONOMOUS_TIMELINE mode")
        return state.with_show_update(show_mode=ShowMode.AUTONOMOUS_TIMELINE)

    def set_degraded_state(self, state: ShowState) -> ShowState:
        """Mark show state as DEGRADED on OBS disconnect (GS-08)."""
        logger.warning("ShowEngine entering DEGRADED state")
        return state.with_show_update(live_status=LiveStatus.DEGRADED)
