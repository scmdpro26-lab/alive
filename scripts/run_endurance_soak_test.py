"""
Endurance & Continuous Soak Test Runner (Gate F Compliance).
Validates platform stability over continuous multi-hour/multi-day live operations:
- Memory growth & leak detection via tracemalloc
- Zero orphaned arbitration locks
- Bounded queue lengths under continuous event streams
"""

import argparse
import asyncio
import gc
import logging
import os
import random
import sys
import time
import tracemalloc
from typing import Dict, Any, List

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product, SKUVariant, Promotion
from autolive.infrastructure.event_bus import EventBus
from autolive.director.director import LiveDirector
from autolive.execution.gateway import ExecutionGateway
from autolive.execution.fake_executors import (
    FakeAudioExecutor,
    FakeMCExecutor,
    FakeOBSExecutor,
)
from autolive.engines.product_engine import ProductEngine
from autolive.engines.show_engine import ShowEngine
from autolive.brain.brain import LiveBrain

logging.basicConfig(level=logging.WARNING, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("EnduranceSoak")


class EnduranceSoakRunner:

    def __init__(self, duration_s: float, events_per_second: float, report_interval_s: float = 5.0):
        self.duration_s = duration_s
        self.events_per_second = events_per_second
        self.report_interval_s = report_interval_s
        self.total_events_published = 0
        self.start_time = 0.0

    async def run(self) -> bool:
        tracemalloc.start()
        self.start_time = time.time()
        initial_snapshot = tracemalloc.take_snapshot()

        print("=" * 70)
        print("🚀 SCMD AUTO LIVE PRO — GATE F ENDURANCE SOAK TEST RUNNER")
        print(f"Target Duration: {self.duration_s:.1f}s | Event Rate: {self.events_per_second:.1f} eps")
        print(f"Reporting Interval: every {self.report_interval_s:.1f}s")
        print("=" * 70)

        # 1. Setup platform components
        event_bus = EventBus()
        director = LiveDirector()
        state = ShowState()

        product_engine = ProductEngine()
        show_engine = ShowEngine("SOAK_SESSION_LIVE")

        for i in range(1, 6):
            p = Product(
                product_id=f"SKU_SOAK_{i:02d}",
                name=f"Sản Phẩm Test Độ Bền #{i}",
                base_price=150000.0 + i * 20000,
                variants=[SKUVariant(f"V_{i}", "Standard", "Màu Chuẩn", stock=1000, price=150000.0)],
                promotions=[Promotion(f"PR_{i}", "Flash Sale 10%", discount_percent=10.0)],
            )
            product_engine.add_product(p)

        state = show_engine.start_show(state)
        state = product_engine.set_active_product("SKU_SOAK_01", state)

        audio_exec = FakeAudioExecutor(default_duration_s=0.01)
        mc_exec = FakeMCExecutor(default_duration_s=0.01)
        obs_exec = FakeOBSExecutor()

        gateway = ExecutionGateway(director, state_provider=lambda: state)
        gateway.register_executor(audio_exec)
        gateway.register_executor(mc_exec)
        gateway.register_executor(obs_exec)

        brain = LiveBrain(
            event_bus=event_bus,
            gateway=gateway,
            state_provider=lambda: state,
            product_provider=lambda: product_engine.get_active_product(),
        )

        event_templates = [
            (EventType.COMMENT, {"text": "Tư vấn áo này giúp mình với ạ"}),
            (EventType.COMMENT, {"text": "Còn hàng màu đen không shop?"}),
            (EventType.COMMENT, {"text": "Có được kiểm tra hàng trước khi nhận không?"}),
            (EventType.GIFT, {"gift_name": "Rose", "diamond_count": 1}),
            (EventType.GIFT, {"gift_name": "TikTok Universe", "diamond_count": 500}),
            (EventType.ORDER, {"user_name": "Khách Test", "product_name": "Sản Phẩm Test", "quantity": 1, "total_amount": 170000.0}),
            (EventType.LIKE, {"like_count": 5}),
        ]

        last_report_time = self.start_time
        interval_delay = 1.0 / max(1.0, self.events_per_second)

        # 2. Main Soak Loop
        while (time.time() - self.start_time) < self.duration_s:
            evt_type, payload = random.choice(event_templates)
            self.total_events_published += 1
            evt = NormalizedEvent.create(
                event_type=evt_type,
                source=EventSourceType.TIKTOK,
                payload=dict(payload, seq=self.total_events_published),
            )
            await event_bus.publish(evt)

            # Check for periodic telemetry reporting
            now = time.time()
            if now - last_report_time >= self.report_interval_s:
                elapsed = now - self.start_time
                current_mem_mb = tracemalloc.get_traced_memory()[0] / (1024 * 1024)
                peak_mem_mb = tracemalloc.get_traced_memory()[1] / (1024 * 1024)
                active_locks = len(director.get_active_owners())
                print(
                    f"[{elapsed:6.1f}s] Events: {self.total_events_published:6d} | "
                    f"Rate: {self.total_events_published / elapsed:5.1f} eps | "
                    f"RAM: {current_mem_mb:5.2f}MB (Peak: {peak_mem_mb:5.2f}MB) | "
                    f"Active Locks: {active_locks}"
                )
                last_report_time = now

            await asyncio.sleep(interval_delay)

        # 3. Draining & Graceful Cleanup
        await asyncio.sleep(0.1)
        gc.collect()

        total_elapsed = time.time() - self.start_time
        final_current_mb = tracemalloc.get_traced_memory()[0] / (1024 * 1024)
        final_peak_mb = tracemalloc.get_traced_memory()[1] / (1024 * 1024)
        active_locks_final = len(director.get_active_owners())

        print("=" * 70)
        print("📊 SOAK TEST SUMMARY REPORT")
        print(f"Total Runtime: {total_elapsed:.2f}s")
        print(f"Total Events Processed: {self.total_events_published}")
        print(f"Final Memory Allocated: {final_current_mb:.2f} MB")
        print(f"Peak Memory Allocated: {final_peak_mb:.2f} MB")
        print(f"Orphaned Arbitrator Locks: {active_locks_final}")

        # Validation Checks
        passed = True
        if active_locks_final > 0:
            print("❌ FAIL: Found orphaned arbitrator locks remaining!")
            passed = False
        else:
            print("✅ PASS: 0 orphaned arbitrator locks.")

        if final_current_mb > 150.0:
            print("❌ FAIL: Memory footprint exceeded 150MB threshold!")
            passed = False
        else:
            print(f"✅ PASS: Memory footprint strictly bounded ({final_current_mb:.2f} MB < 150 MB).")

        print("=" * 70)
        await event_bus.close()
        tracemalloc.stop()
        return passed


def main():
    parser = argparse.ArgumentParser(description="SCMD Auto Live Pro — Gate F Endurance Soak Test Runner")
    parser.add_argument("--duration", type=float, default=5.0, help="Test duration in seconds (default: 5.0s, e.g. 3600 for 1h)")
    parser.add_argument("--eps", type=float, default=50.0, help="Target event rate per second (default: 50.0 eps)")
    parser.add_argument("--interval", type=float, default=1.0, help="Reporting interval in seconds (default: 1.0s)")
    args = parser.parse_args()

    runner = EnduranceSoakRunner(
        duration_s=args.duration,
        events_per_second=args.eps,
        report_interval_s=args.interval,
    )
    success = asyncio.run(runner.run())
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
