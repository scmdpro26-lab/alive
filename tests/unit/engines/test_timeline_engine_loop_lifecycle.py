"""
Unit test for TimelineEngine event loop lifecycle, coroutine cleanup, and unawaited warning prevention.
"""

import asyncio
import warnings
import pytest
from unittest.mock import MagicMock

from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment, FlashSaleTimerConfig
from autolive.execution.gateway import ExecutionGateway


def test_start_outside_event_loop_does_not_leak_unawaited_coroutine():
    """
    Verifies that calling TimelineEngine.start() when no asyncio event loop is running
    does NOT leak an unawaited coroutine or emit RuntimeWarning.
    """
    gateway = MagicMock(spec=ExecutionGateway)
    engine = TimelineEngine(gateway=gateway)
    
    segments = [
        TimelineSegment(segment_id="seg1", title="Hook", script_text="Xin chao quy khach", duration_s=4.0)
    ]
    engine.set_segments(segments)

    with warnings.catch_warnings(record=True) as recorded_warnings:
        warnings.simplefilter("always")
        engine.start()
        
        # Check no RuntimeWarning about unawaited coroutine was raised
        coroutine_warnings = [
            w for w in recorded_warnings 
            if issubclass(w.category, RuntimeWarning) and "coroutine" in str(w.message).lower()
        ]
        assert len(coroutine_warnings) == 0, f"Leaked unawaited coroutines: {coroutine_warnings}"


@pytest.mark.anyio
async def test_timeline_loop_spawns_and_runs_in_active_event_loop():
    """
    Verifies that inside an active event loop, the timeline loop is spawned properly
    and cycles through segments.
    """
    gateway = MagicMock(spec=ExecutionGateway)
    
    async def fake_submit(*args, **kwargs):
        decision = MagicMock()
        decision.verdict = MagicMock(value="ALLOW")
        return decision

    gateway.submit_and_execute = fake_submit

    engine = TimelineEngine(gateway=gateway)
    segments = [
        TimelineSegment(segment_id="seg1", title="Hook", script_text="Xin chao", duration_s=0.1)
    ]
    engine.set_segments(segments)
    engine.start()

    assert engine._loop_task is not None
    assert not engine._loop_task.done()

    # Let the loop execute one cycle
    await asyncio.sleep(0.2)
    assert engine._is_running

    engine.stop()
    assert engine._loop_task is None or engine._loop_task.done()
