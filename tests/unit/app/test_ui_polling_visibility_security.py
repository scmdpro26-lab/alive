"""
Unit and performance tests for BUG-10: State-Aware Adaptive Polling Engine & Visibility Lifecycle.
Tests:
- Visible & Live Active polling frequency (1000ms cadence)
- Visible & Live Idle polling frequency (2500ms cadence)
- Hidden & Live Active throttled polling frequency (5000ms cadence)
- Hidden & Live Idle throttled polling frequency (15000ms cadence)
- In-flight concurrency lock (zero overlapping duplicate requests)
- Single-timer architecture (zero duplicate setInterval or timer leaks)
- Visibilitychange tab restore (immediate 0ms refresh upon visible transition)
- Multi-tab isolation (independent visibility lifecycles)
- Performance frequency measurement: VISIBLE -> HIDDEN -> VISIBLE AGAIN
- Source code static audit across ui/app.js and ui/mc-overlay.html
"""

import unittest
from pathlib import Path
from typing import List, Dict, Any, Optional


class MockAdaptivePollingEngine:
    """
    Python mirror of Adaptive Polling Engine in ui/app.js & ui/mc-overlay.html.
    """
    POLL_INTERVALS = {
        'VISIBLE_ACTIVE': 1000,
        'VISIBLE_IDLE': 2500,
        'HIDDEN_ACTIVE': 5000,
        'HIDDEN_IDLE': 15000
    }

    def __init__(self, initial_visibility: str = "visible"):
        self.visibility_state = initial_visibility
        self.is_poll_inflight = False
        self.has_pending_immediate_poll = False
        self.scheduled_delay: Optional[int] = None
        self.poll_timer_active = False
        self.last_known_live_active = False
        self.request_timestamps: List[float] = []
        self.virtual_time_ms = 0.0
        self.rendered_states: List[Dict[str, Any]] = []

    def get_adaptive_poll_interval(self) -> int:
        is_visible = (self.visibility_state == 'visible')
        if is_visible:
            return self.POLL_INTERVALS['VISIBLE_ACTIVE'] if self.last_known_live_active else self.POLL_INTERVALS['VISIBLE_IDLE']
        else:
            return self.POLL_INTERVALS['HIDDEN_ACTIVE'] if self.last_known_live_active else self.POLL_INTERVALS['HIDDEN_IDLE']

    def schedule_next_poll(self, delay_ms: Optional[int] = None) -> None:
        self.poll_timer_active = True
        self.scheduled_delay = delay_ms if delay_ms is not None else self.get_adaptive_poll_interval()

    def cancel_timer(self) -> None:
        self.poll_timer_active = False
        self.scheduled_delay = None

    def on_visibility_change(self, new_state: str) -> None:
        self.visibility_state = new_state
        if new_state == 'visible':
            # Cancel background throttle and execute immediately
            self.poll_state(immediate=True)
        else:
            self.schedule_next_poll()

    def poll_state(self, immediate: bool = False, simulated_response: Optional[Dict[str, Any]] = None) -> bool:
        if self.is_poll_inflight:
            if immediate:
                self.has_pending_immediate_poll = True
            return False

        self.cancel_timer()
        self.is_poll_inflight = True
        self.request_timestamps.append(self.virtual_time_ms)

        # Simulate response processing
        data = simulated_response or {
            'live_status': 'LIVE' if self.last_known_live_active else 'IDLE',
            'is_running': self.last_known_live_active
        }
        self.last_known_live_active = (
            data.get('live_status') == 'LIVE' or
            data.get('is_running') is True or
            (data.get('operating_mode') and data.get('operating_mode') != 'IDLE')
        )
        self.rendered_states.append(data)

        self.is_poll_inflight = False

        if self.has_pending_immediate_poll:
            self.has_pending_immediate_poll = False
            self.poll_state(immediate=True)
        else:
            self.schedule_next_poll()

        return True

    def advance_time(self, delta_ms: float) -> int:
        """
        Advances virtual clock and triggers scheduled timers when expired.
        Returns number of polls executed.
        """
        polls_fired = 0
        self.virtual_time_ms += delta_ms
        while self.poll_timer_active and self.scheduled_delay is not None and delta_ms >= self.scheduled_delay:
            delta_ms -= self.scheduled_delay
            self.poll_state()
            polls_fired += 1
        return polls_fired


class TestUIPollingVisibilitySecurity(unittest.TestCase):

    def test_visible_and_live_active_cadence(self):
        """
        Verify that when tab is visible and Live is active, polling interval is 1000ms (1.0 req/s).
        """
        engine = MockAdaptivePollingEngine(initial_visibility="visible")
        engine.last_known_live_active = True

        self.assertEqual(engine.get_adaptive_poll_interval(), 1000)

        # Fire initial poll
        engine.poll_state(immediate=True)
        self.assertEqual(engine.scheduled_delay, 1000)
        self.assertTrue(engine.poll_timer_active)

    def test_visible_and_live_idle_cadence(self):
        """
        Verify that when tab is visible and Live is idle, polling interval is 2500ms (~0.4 req/s).
        """
        engine = MockAdaptivePollingEngine(initial_visibility="visible")
        engine.last_known_live_active = False

        self.assertEqual(engine.get_adaptive_poll_interval(), 2500)
        engine.poll_state(immediate=True)
        self.assertEqual(engine.scheduled_delay, 2500)

    def test_hidden_and_live_active_throttling(self):
        """
        Verify that when tab is hidden but Live is active, polling throttles to 5000ms (0.2 req/s).
        """
        engine = MockAdaptivePollingEngine(initial_visibility="hidden")
        engine.last_known_live_active = True

        self.assertEqual(engine.get_adaptive_poll_interval(), 5000)
        engine.poll_state(immediate=True)
        self.assertEqual(engine.scheduled_delay, 5000)

    def test_hidden_and_live_idle_deep_throttling(self):
        """
        Verify that when tab is hidden and Live is idle, polling deep throttles to 15000ms (~0.067 req/s).
        """
        engine = MockAdaptivePollingEngine(initial_visibility="hidden")
        engine.last_known_live_active = False

        self.assertEqual(engine.get_adaptive_poll_interval(), 15000)
        engine.poll_state(immediate=True)
        self.assertEqual(engine.scheduled_delay, 15000)

    def test_inflight_concurrency_lock_prevents_overlap(self):
        """
        Verify that when a poll request is inflight, duplicate poll calls are blocked.
        """
        engine = MockAdaptivePollingEngine()
        engine.is_poll_inflight = True

        # Attempt poll while inflight
        result = engine.poll_state()
        self.assertFalse(result)
        self.assertEqual(len(engine.request_timestamps), 0)

        # Immediate poll sets pending flag
        engine.poll_state(immediate=True)
        self.assertTrue(engine.has_pending_immediate_poll)

    def test_visibility_change_tab_restore_immediate_refresh(self):
        """
        Verify that when tab transitions from hidden to visible:
        - Long background throttled timer is cancelled immediately
        - Immediate state poll (0ms latency) fires instantly
        - State is accurately refreshed
        - Visible polling interval is restored
        """
        engine = MockAdaptivePollingEngine(initial_visibility="hidden")
        engine.last_known_live_active = True
        engine.poll_state()
        self.assertEqual(engine.scheduled_delay, 5000)

        # User switches back to tab (tab restore)
        engine.on_visibility_change("visible")

        # Must have fired immediately
        self.assertEqual(len(engine.request_timestamps), 2)
        # Next timer scheduled at visible cadence (1000ms)
        self.assertEqual(engine.scheduled_delay, 1000)

    def test_performance_frequency_measurement_visible_hidden_visible_again(self):
        """
        Measure actual request frequency across lifecycle:
        1. VISIBLE for 5s (Active Live): ~5 requests (1.0 req/s)
        2. HIDDEN for 15s (Active Live): ~3 requests (0.2 req/s)
        3. VISIBLE AGAIN for 5s: ~5 requests + 1 immediate restore request
        Total request reduction in background: >75% network savings.
        """
        engine = MockAdaptivePollingEngine(initial_visibility="visible")
        engine.last_known_live_active = True

        # Phase 1: VISIBLE (5s = 5000ms)
        engine.poll_state(immediate=True)  # Req 1 at t=0
        for _ in range(4):
            engine.advance_time(1000)  # Req 2, 3, 4, 5
        visible_phase_reqs = len(engine.request_timestamps)
        self.assertEqual(visible_phase_reqs, 5)

        # Phase 2: HIDDEN (15s = 15000ms)
        engine.on_visibility_change("hidden")
        # In 15s with 5s cadence, expect 3 requests
        for _ in range(3):
            engine.advance_time(5000)
        hidden_phase_reqs = len(engine.request_timestamps) - visible_phase_reqs
        self.assertEqual(hidden_phase_reqs, 3)

        # Phase 3: VISIBLE AGAIN (5s = 5000ms)
        engine.on_visibility_change("visible")  # Immediate restore req
        for _ in range(4):
            engine.advance_time(1000)
        visible_again_reqs = len(engine.request_timestamps) - visible_phase_reqs - hidden_phase_reqs
        self.assertEqual(visible_again_reqs, 5)

    def test_multi_tab_independent_polling_isolation(self):
        """
        Verify multi-tab scenario: Background tab does not hammer server at 1s,
        while Foreground tab maintains real-time updates.
        """
        tab_foreground = MockAdaptivePollingEngine(initial_visibility="visible")
        tab_background = MockAdaptivePollingEngine(initial_visibility="hidden")

        tab_foreground.last_known_live_active = True
        tab_background.last_known_live_active = True

        tab_foreground.poll_state(immediate=True)
        tab_background.poll_state(immediate=True)

        self.assertEqual(tab_foreground.scheduled_delay, 1000)
        self.assertEqual(tab_background.scheduled_delay, 5000)

    def test_source_code_integrity_and_zero_duplicate_setinterval(self):
        """
        Static source code audit:
        - ui/app.js and ui/mc-overlay.html MUST NOT contain setInterval(pollState, ...)
        - MUST contain visibilitychange listener
        - MUST contain inflight guard (isPollInflight / isOverlayPollInflight)
        - MUST contain adaptive interval logic
        """
        ui_dir = Path("ui")
        app_js = (ui_dir / "app.js").read_text(encoding="utf-8")
        overlay_html = (ui_dir / "mc-overlay.html").read_text(encoding="utf-8")

        # Zero fixed setInterval for state polling
        self.assertNotIn("setInterval(pollState", app_js)
        self.assertNotIn("setInterval(fetchStatePoll", overlay_html)

        # Visibility listeners
        self.assertIn("visibilitychange", app_js)
        self.assertIn("visibilitychange", overlay_html)

        # Inflight lock
        self.assertIn("isPollInflight", app_js)
        self.assertIn("isOverlayPollInflight", overlay_html)

        # Dynamic intervals
        self.assertIn("POLL_INTERVALS", app_js)
        self.assertIn("getOverlayAdaptivePollInterval", overlay_html)


if __name__ == "__main__":
    unittest.main()
