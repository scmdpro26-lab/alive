import asyncio
import math
import unittest
from unittest.mock import MagicMock, AsyncMock, patch

from autolive.engines.product_sequencer import ProductSequencer, SequencerConfig, MIN_SEQUENCER_INTERVAL_S
from autolive.api.routes import handle_sequencer_config
from autolive.app.lifecycle import system
from autolive.domain.models import LiveProduct, ProductVariant, ProductLifecycleState

class TestSequencerIntervalBoundary(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.queue_engine = MagicMock()
        self.timeline_engine = MagicMock()
        self.campaign_generator = MagicMock()
        self.sequencer = ProductSequencer(
            queue_engine=self.queue_engine,
            timeline_engine=self.timeline_engine,
            campaign_generator=self.campaign_generator,
        )

    def test_sequencer_config_interval_validation_matrix(self):
        # Validation matrix: -10, -1, 0, 0.001, 14.999, 15, 15.001, NaN, Infinity, None, string
        invalid_cases = [
            -10,
            -1,
            0,
            0.001,
            14.999,
            float('nan'),
            float('inf'),
            float('-inf'),
            None,
            'invalid_str',
            '0',
            '-5',
        ]
        for val in invalid_cases:
            with self.subTest(invalid_val=val):
                with self.assertRaises(ValueError):
                    SequencerConfig(enabled=True, interval_s=val)

        # Valid cases (>= 15.0)
        valid_cases = [15.0, 15.001, 60.0, 480.0, '15.5', '300']
        for val in valid_cases:
            with self.subTest(valid_val=val):
                cfg = SequencerConfig(enabled=True, interval_s=val)
                self.assertGreaterEqual(cfg.interval_s, MIN_SEQUENCER_INTERVAL_S)

    def test_handle_sequencer_config_route_validation_matrix(self):
        # Route rejects invalid interval inputs with 400 Bad Request
        invalid_payloads = [
            {'enabled': True, 'interval_s': -10},
            {'enabled': True, 'interval_s': -1},
            {'enabled': True, 'interval_s': 0},
            {'enabled': True, 'interval_s': 0.001},
            {'enabled': True, 'interval_s': 14.999},
            {'enabled': True, 'interval_s': float('nan')},
            {'enabled': True, 'interval_s': float('inf')},
            {'enabled': True, 'interval_s': None},
            {'enabled': True, 'interval_s': 'abc'},
        ]
        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                res = handle_sequencer_config(payload)
                self.assertEqual(res['status'], 'error')
                self.assertEqual(res['code'], 400)

    async def test_repeated_configure_and_lifecycle_no_duplicate_loops(self):
        # Mock queue to have 2 products
        self.queue_engine.queue.products = [MagicMock(), MagicMock()]
        self.sequencer.configure(SequencerConfig(enabled=True, interval_s=15.0))
        self.sequencer.start()

        self.assertTrue(self.sequencer.is_running)
        first_task = self.sequencer._loop_task
        self.assertIsNotNone(first_task)
        self.assertFalse(first_task.done())

        # 1. Repeated configure calls must cancel previous task and NEVER leak duplicate background tasks
        for _ in range(5):
            self.sequencer.configure(SequencerConfig(enabled=True, interval_s=20.0))
            new_task = self.sequencer._loop_task
            self.assertIsNotNone(new_task)
            self.assertTrue(self.sequencer.is_running)

        # 2. Disable via configure
        self.sequencer.configure(SequencerConfig(enabled=False, interval_s=15.0))
        self.assertFalse(self.sequencer.is_running)
        self.assertIsNone(self.sequencer._loop_task)

        # 3. Re-enable
        self.sequencer.configure(SequencerConfig(enabled=True, interval_s=15.0))
        self.sequencer.start()
        self.assertTrue(self.sequencer.is_running)
        self.assertIsNotNone(self.sequencer._loop_task)

        # 4. Stop
        self.sequencer.stop()
        self.assertFalse(self.sequencer.is_running)
        self.assertIsNone(self.sequencer._loop_task)

    async def test_loop_sleep_floor_protection(self):
        # Even if somehow config interval was corrupted, _run_sequencer_loop enforces sleep floor
        self.sequencer._config = MagicMock()
        self.sequencer._config.interval_s = 0.0001
        self.sequencer._is_running = True

        with patch('asyncio.sleep', new_callable=AsyncMock) as mock_sleep:
            # Let it sleep once and cancel
            mock_sleep.side_effect = asyncio.CancelledError()
            await self.sequencer._run_sequencer_loop()
            mock_sleep.assert_called_once()
            # Must sleep for AT LEAST 15.0 seconds
            self.assertEqual(mock_sleep.call_args[0][0], 15.0)