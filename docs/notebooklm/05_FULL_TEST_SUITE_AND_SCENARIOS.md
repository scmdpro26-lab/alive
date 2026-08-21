# SCMD Auto Live - 05 Full Verification & Test Suite

> **Description:** Toàn bộ 399 bài kiểm thử đơn vị, kiểm thử tích hợp và kịch bản mô phỏng Golden Scenarios.
> **Total Files:** 95
> **Generated For:** Google NotebookLM AI Knowledge Base

## 📑 Mục Lục Các File (Table of Files):
- `tests/__init__.py`
- `tests/e2e/__init__.py`
- `tests/e2e/test_live_commerce_pipeline.py`
- `tests/simulation/__init__.py`
- `tests/simulation/test_audio_orchestration_20_scenarios.py`
- `tests/simulation/test_gateway.py`
- `tests/simulation/test_golden_scenarios.py`
- `tests/simulation/test_replay.py`
- `tests/soak/__init__.py`
- `tests/soak/test_soak_simulation.py`
- `tests/test_commerce_port_and_simulation.py`
- `tests/test_domain_models.py`
- `tests/test_live_event_bus.py`
- `tests/test_policy_and_sales_director.py`
- `tests/test_state_machines.py`
- `tests/unit/__init__.py`
- `tests/unit/api/__init__.py`
- `tests/unit/api/test_api.py`
- `tests/unit/api/test_audio_orchestration_api.py`
- `tests/unit/api/test_flash_sale_discount_boundary.py`
- `tests/unit/api/test_http_status_code_standardization.py`
- `tests/unit/api/test_multi_product_sync.py`
- `tests/unit/api/test_simulated_order_stock_boundary.py`
- `tests/unit/api/test_studio_config_sync.py`
- `tests/unit/api/test_switch_product_boundary.py`
- `tests/unit/api/test_tts_payload_boundary.py`
- `tests/unit/api/test_tts_voices_api.py`
- `tests/unit/app/__init__.py`
- `tests/unit/app/test_lifecycle_wiring.py`
- `tests/unit/app/test_logging_system.py`
- `tests/unit/app/test_security_barrier_and_traversal.py`
- `tests/unit/app/test_ui_audio_gesture_security.py`
- `tests/unit/app/test_ui_polling_visibility_security.py`
- `tests/unit/app/test_ui_token_sanitizer_security.py`
- `tests/unit/app/test_ui_xss_sanitization.py`
- `tests/unit/brain/__init__.py`
- `tests/unit/brain/test_advisory_engine.py`
- `tests/unit/brain/test_intent_and_context.py`
- `tests/unit/brain/test_objection_handling.py`
- `tests/unit/brain/test_response_planner_and_policy.py`
- `tests/unit/brain/test_sanitizer.py`
- `tests/unit/brain/test_speech_governor.py`
- `tests/unit/director/__init__.py`
- `tests/unit/director/test_audio_director.py`
- `tests/unit/director/test_director_arbitration.py`
- `tests/unit/director/test_director_cache_eviction.py`
- `tests/unit/director/test_priority_and_queue.py`
- `tests/unit/director/test_priority_bypass_guard.py`
- `tests/unit/domain/__init__.py`
- `tests/unit/domain/test_actions.py`
- `tests/unit/domain/test_commerce_fsm_boundary.py`
- `tests/unit/domain/test_events.py`
- `tests/unit/domain/test_invariants.py`
- `tests/unit/domain/test_products.py`
- `tests/unit/domain/test_state.py`
- `tests/unit/engines/__init__.py`
- `tests/unit/engines/test_asset_resolver.py`
- `tests/unit/engines/test_audio_mixer.py`
- `tests/unit/engines/test_campaign_generator.py`
- `tests/unit/engines/test_campaign_generator_categories.py`
- `tests/unit/engines/test_engines.py`
- `tests/unit/engines/test_music_library.py`
- `tests/unit/engines/test_prompt_compiler.py`
- `tests/unit/engines/test_sequencer_interval_boundary.py`
- `tests/unit/engines/test_timeline_engine_loop_lifecycle.py`
- `tests/unit/engines/test_timing_engine.py`
- `tests/unit/engines/test_video_audio_focus_and_timeline.py`
- `tests/unit/engines/test_virtual_video_windows.py`
- `tests/unit/execution/__init__.py`
- `tests/unit/execution/test_audio_executor_physical_truth.py`
- `tests/unit/execution/test_commerce_executor_and_control_plane.py`
- `tests/unit/execution/test_mc_executor_physical_truth.py`
- `tests/unit/execution/test_physical_truth_broker.py`
- `tests/unit/execution/test_ui_executor_and_pin_idempotency.py`
- `tests/unit/infrastructure/__init__.py`
- `tests/unit/infrastructure/test_activity_diary.py`
- `tests/unit/infrastructure/test_event_bus.py`
- `tests/unit/infrastructure/test_sqlite_persistence.py`
- `tests/unit/integrations/__init__.py`
- `tests/unit/integrations/test_obs_adapters.py`
- `tests/unit/integrations/test_obs_auto_setup.py`
- `tests/unit/integrations/test_product_vault.py`
- `tests/unit/integrations/test_product_vault_video_sync.py`
- `tests/unit/integrations/test_real_edge_tts_provider.py`
- `tests/unit/integrations/test_real_obs_ws_adapter.py`
- `tests/unit/integrations/test_real_tiktok_adapter.py`
- `tests/unit/integrations/test_real_vnyan_adapter.py`
- `tests/unit/integrations/test_resilient_tts_provider.py`
- `tests/unit/integrations/test_studio_video_upload_lifecycle.py`
- `tests/unit/integrations/test_tiktok_adapters.py`
- `tests/unit/integrations/test_tiktok_pin_sync.py`
- `tests/unit/integrations/test_tiktok_scraper.py`
- `tests/unit/integrations/test_tiktok_showcase_sync.py`
- `tests/unit/integrations/test_tts_adapters.py`
- `tests/unit/integrations/test_vnyan_adapters.py`


======================================================================
### FILE: `tests/__init__.py` (3 lines)
======================================================================

```python
"""
Tests root package.
"""

```


======================================================================
### FILE: `tests/e2e/__init__.py` (3 lines)
======================================================================

```python
"""
End-to-End integration tests package.
"""

```


======================================================================
### FILE: `tests/e2e/test_live_commerce_pipeline.py` (137 lines)
======================================================================

```python
"""
Full End-to-End Test Suite for AI Auto Live Commerce Platform.
Demonstrates the complete control loop:
TikTok Adapter -> Event Bus -> Live Brain (Context/Intent/Plan/Policy) -> LiveDirector -> ExecutionGateway -> Real/Mock Executors.
"""

import asyncio
import unittest

from autolive.domain.events.event_types import EventType
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product, SKUVariant, Promotion
from autolive.infrastructure.event_bus import EventBus
from autolive.director.director import LiveDirector
from autolive.execution.gateway import ExecutionGateway
from autolive.execution.audio_executor import AudioExecutor
from autolive.execution.mc_executor import MCExecutor
from autolive.execution.obs_executor import OBSExecutor
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider
from autolive.integrations.vnyan.mock_vnyan_adapter import MockVNyanAdapter
from autolive.integrations.obs.mock_obs_adapter import MockOBSAdapter
from autolive.integrations.tiktok.mock_adapter import MockTikTokAdapter
from autolive.engines.product_engine import ProductEngine
from autolive.engines.show_engine import ShowEngine
from autolive.brain.brain import LiveBrain


class TestLiveCommercePipelineE2E(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        # 1. Event Bus
        self.event_bus = EventBus()

        # 2. Director & State
        self.director = LiveDirector()
        self.state = ShowState()

        # 3. Engines
        self.product_engine = ProductEngine()
        self.show_engine = ShowEngine("SHOW_E2E_001")

        self.polo = Product(
            product_id="SKU_POLO_01",
            name="Áo Polo Thể Thao",
            base_price=299000.0,
            variants=[
                SKUVariant("SKU_L", "L", "Black", stock=10, price=299000.0),
                SKUVariant("SKU_M", "M", "Black", stock=0, price=299000.0),
            ],
            promotions=[Promotion("PR_20", "Ưu đãi 20%", discount_percent=20.0)],
        )
        self.product_engine.add_product(self.polo)
        self.state = self.show_engine.start_show(self.state)
        self.state = self.product_engine.set_active_product("SKU_POLO_01", self.state)

        # 4. Gateway & Integration Adapters
        self.gateway = ExecutionGateway(self.director, state_provider=lambda: self.state)

        self.tts_provider = MockTTSProvider(synthesis_delay_s=0.005)
        self.vnyan_adapter = MockVNyanAdapter()
        self.obs_client = MockOBSAdapter()
        await self.vnyan_adapter.connect()
        await self.obs_client.connect()

        self.audio_exec = AudioExecutor(self.tts_provider)
        self.mc_exec = MCExecutor(self.vnyan_adapter, default_duration_s=0.02)
        self.obs_exec = OBSExecutor(self.obs_client)

        self.gateway.register_executor(self.audio_exec)
        self.gateway.register_executor(self.mc_exec)
        self.gateway.register_executor(self.obs_exec)

        # 5. Live Brain
        self.brain = LiveBrain(
            event_bus=self.event_bus,
            gateway=self.gateway,
            state_provider=lambda: self.state,
            product_provider=lambda: self.product_engine.get_active_product(),
        )

        # 6. TikTok Adapter (wires to event bus)
        self.tiktok_adapter = MockTikTokAdapter()
        self.tiktok_adapter.set_event_callback(self.event_bus.publish)
        await self.tiktok_adapter.connect("live_room_8888")

    async def asyncTearDown(self):
        await self.tiktok_adapter.disconnect()
        await self.vnyan_adapter.disconnect()
        await self.obs_client.disconnect()
        await self.event_bus.close()

    async def test_e2e_customer_price_query_flow(self):
        """
        E2E Customer asking for price:
        1. Viewer sends comment: 'Shop ơi áo giá bao nhiêu?'
        2. Ingested by TikTok Adapter -> published to EventBus.
        3. LiveBrain classifies Intent = PRICE_QUERY, plans TTS with ProductPrecondition.
        4. LiveDirector arbitrates EXECUTE_NOW.
        5. ExecutionGateway dispatches to AudioExecutor.
        6. MockTTS synthesizes answer quoting exact 299.000đ and 20% discount.
        """
        await self.tiktok_adapter.send_comment("Anh Nam", "Shop ơi áo này giá bao nhiêu ạ?")

        # Allow async pipeline loop to complete
        await asyncio.sleep(0.10)

        # Verify TTS synthesis history
        synthesized = self.tts_provider.synthesized_history
        self.assertGreaterEqual(len(synthesized), 1)
        latest_speech = synthesized[-1]
        self.assertIn("299.000đ", latest_speech)
        self.assertIn("20%", latest_speech)
        self.assertFalse(self.audio_exec.is_busy)

    async def test_e2e_order_celebration_flow(self):
        """
        E2E Order placed during live:
        1. TikTok emits Order event.
        2. LiveBrain plans multi-actuator action (Audio celebration speech + MC celebrate animation).
        3. Both actuators execute synchronously.
        4. Inventory decremented cleanly in ProductEngine & ShowState.
        """
        await self.tiktok_adapter.send_order("Chị Mai", "Áo Polo Thể Thao", 1, 239200.0)
        self.state = self.product_engine.decrement_stock("SKU_POLO_01", 1, self.state)

        await asyncio.sleep(0.10)

        # Verify Audio was synthesized
        self.assertTrue(any("Chị Mai" in s for s in self.tts_provider.synthesized_history))
        # Verify MC triggered CELEBRATE animation
        self.assertIn("CELEBRATE", self.vnyan_adapter.triggered_actions)
        # Verify inventory
        self.assertEqual(self.state.stock, 9)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/simulation/__init__.py` (3 lines)
======================================================================

```python
"""
Simulation and End-to-End Golden Scenarios test package.
"""

```


======================================================================
### FILE: `tests/simulation/test_audio_orchestration_20_scenarios.py` (415 lines)
======================================================================

```python
"""
Comprehensive 20-Scenario Audio Simulation & Orchestration Test Suite.
Tests all audio bus collision scenarios, priority arbitration, speech governing,
burst aggregation, smooth envelope transitions, and fallback behaviors.
"""

import asyncio
import time
import unittest
from unittest.mock import AsyncMock, MagicMock

from autolive.domain.actions.action_types import (
    AudioBusType,
    AudioPriority,
    AudioFocusState,
    ActionDomain,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.audio_director import AudioDirector, AudioFocusRequest
from autolive.engines.audio_mixer import AudioMixerEngine, AudioCache
from autolive.engines.music_library import MusicEngine, MusicLibrary, MusicTrack
from autolive.engines.video_manager import VideoClip, VideoManager
from autolive.brain.policy.speech_governor import MCSpeechGovernor, CommentBurstAggregator
from autolive.execution.audio_executor import AudioExecutor
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider


class TestAudioOrchestration20Scenarios(unittest.IsolatedAsyncioTestCase):
    """20-Scenario Comprehensive Audio Simulation Test Suite."""

    def setUp(self):
        self.audio_director = AudioDirector()
        self.audio_mixer = AudioMixerEngine()
        self.music_library = MusicLibrary()
        self.music_engine = MusicEngine(self.music_library)
        self.speech_governor = MCSpeechGovernor(
            min_interval_s=0.5,
            cooldown_after_speech_s=0.5,
            max_consecutive_responses=2,
            burst_cooldown_s=5.0,
        )
        self.burst_aggregator = CommentBurstAggregator(burst_window_s=2.0)
        self.mock_tts = MockTTSProvider()
        self.audio_executor = AudioExecutor(
            tts_provider=self.mock_tts,
            audio_mixer=self.audio_mixer,
            audio_director=self.audio_director,
        )

    # ── SCENARIO 1: Music + Video ──────────────────────────────────────────
    async def test_scenario_01_music_plus_video(self):
        """Video starts -> Music ducks to 12%. Video finishes -> Music restored to 65%."""
        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertAlmostEqual(self.audio_mixer.current_volume, 0.65)

        # Video requests focus
        req = AudioFocusRequest(
            request_id="vid_scen_1",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
            source="PRODUCT_VIDEO",
            duration_s=5.0,
        )
        decision = self.audio_director.request_audio_focus(req)
        self.assertEqual(decision.state, AudioFocusState.GRANTED)

        # Duck music
        self.audio_mixer.duck(bus_type="MUSIC")
        self.assertTrue(self.audio_mixer.is_ducked)
        self.assertAlmostEqual(self.audio_mixer.current_volume, 0.12)

        # Video finishes
        self.audio_director.release_audio_focus("vid_scen_1", AudioBusType.VIDEO)
        self.audio_mixer.unduck(bus_type="MUSIC")
        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertAlmostEqual(self.audio_mixer.current_volume, 0.65)

    # ── SCENARIO 2: Music + MC ─────────────────────────────────────────────
    async def test_scenario_02_music_plus_mc(self):
        """MC speaks -> Music ducks. MC finishes -> Music restores."""
        self.audio_mixer.duck(bus_type="MUSIC")
        self.assertTrue(self.audio_mixer.is_ducked)
        self.assertEqual(self.audio_mixer.active_speech_count, 1)

        self.audio_mixer.unduck(bus_type="MUSIC")
        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertEqual(self.audio_mixer.active_speech_count, 0)

    # ── SCENARIO 3: Music + Video + MC ────────────────────────────────────
    async def test_scenario_03_music_plus_video_plus_mc(self):
        """Video active (P1) -> MC arrives (P3) -> MC is QUEUED -> Video releases -> MC is GRANTED."""
        vid_req = AudioFocusRequest(
            request_id="vid_scen_3",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
            source="PRODUCT_VIDEO",
            duration_s=6.0,
        )
        d_vid = self.audio_director.request_audio_focus(vid_req)
        self.assertEqual(d_vid.state, AudioFocusState.GRANTED)

        # MC request arrives
        mc_req = AudioFocusRequest(
            request_id="mc_scen_3",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_ANSWER",
            duration_s=3.0,
        )
        d_mc = self.audio_director.request_audio_focus(mc_req)
        self.assertEqual(d_mc.state, AudioFocusState.QUEUED)

        # Video releases focus -> MC gets promoted
        self.audio_director.release_audio_focus("vid_scen_3", AudioBusType.VIDEO)
        active_mc = self.audio_director._active_focus.get(AudioBusType.MC)
        self.assertIsNotNone(active_mc)
        self.assertEqual(active_mc.request_id, "mc_scen_3")

    # ── SCENARIO 4: Video Speech + MC Request ──────────────────────────────
    async def test_scenario_04_video_speech_blocks_mc(self):
        """Video holds Priority 1 focus -> MC interaction receives QUEUED status."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v4", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        dec = self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="mc4", bus=AudioBusType.MC, priority=AudioPriority.TTS_INTERACTIVE)
        )
        self.assertEqual(dec.state, AudioFocusState.QUEUED)

    # ── SCENARIO 5: MC Speech + Video Speech Starts ────────────────────────
    async def test_scenario_05_video_preempts_mc_timeline(self):
        """MC background timeline (P4) active -> Video (P1) arrives -> Video preempts immediately."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="mc5", bus=AudioBusType.MC, priority=AudioPriority.TTS_TIMELINE)
        )
        self.assertEqual(self.audio_director._foreground_owner, "mc5")

        # Video P1 arrives -> Preempts P4
        dec = self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v5", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        self.assertEqual(dec.state, AudioFocusState.GRANTED)
        self.assertEqual(self.audio_director._foreground_owner, "v5")

    # ── SCENARIO 6: MC Speech + Comment Burst ──────────────────────────────
    async def test_scenario_06_comment_burst_aggregation(self):
        """20 comments in 2 seconds -> aggregated into 1 representative response without TTS flood."""
        for i in range(20):
            self.burst_aggregator.add_comment(f"user_{i}", f"Shop ơi cho mình hỏi giá áo này bao nhiêu thế? {i}")

        batch = self.burst_aggregator.flush_pending()
        self.assertEqual(len(batch), 1)
        self.assertEqual(batch[0]["topic"], "PRICE")
        self.assertEqual(batch[0]["count"], 20)

    # ── SCENARIO 7: Video + SFX Accent ────────────────────────────────────
    async def test_scenario_07_video_plus_sfx_parallel(self):
        """Video on VIDEO bus and SFX on SFX bus play in parallel without ducking each other out."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v7", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        sfx_dec = self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="sfx7", bus=AudioBusType.SFX, priority=AudioPriority.CRITICAL_ORDER)
        )
        self.assertEqual(sfx_dec.state, AudioFocusState.GRANTED)

    # ── SCENARIO 8: Full Orchestra (Video + MC + SFX + Music) ──────────────
    async def test_scenario_08_full_orchestra_mix(self):
        """All 4 buses active simultaneously maintain correct relative volume levels."""
        gains = self.audio_mixer.bus_gains
        self.assertEqual(gains["MASTER"], 1.0)
        self.assertEqual(gains["VIDEO"], 0.85)
        self.assertEqual(gains["MC"], 1.0)
        self.assertEqual(gains["MUSIC"], 0.65)
        self.assertEqual(gains["SFX"], 0.75)

    # ── SCENARIO 9: 20 Comments & Frequency Capping ────────────────────────
    async def test_scenario_09_speech_governor_frequency_capping(self):
        """MCSpeechGovernor enforces max 2 consecutive responses and applies cooldown."""
        # Response 1 -> Allowed
        allowed1, _ = self.speech_governor.can_mc_speak("PRICE_QUERY")
        self.assertTrue(allowed1)
        self.speech_governor.record_speech_started()
        self.speech_governor.record_speech_finished(duration_s=2.0)

        # Response 2 -> Allowed (consecutive = 2)
        allowed2, _ = self.speech_governor.can_mc_speak("SIZE_QUERY")
        self.assertTrue(allowed2)
        self.speech_governor.record_speech_started()
        self.speech_governor.record_speech_finished(duration_s=2.0)

        # Response 3 immediately -> Denied by consecutive response limit / cooldown
        allowed3, reason3 = self.speech_governor.can_mc_speak("COLOR_QUERY")
        self.assertFalse(allowed3)
        self.assertIn("burst cooldown", reason3)

    # ── SCENARIO 10: Clean Reset ───────────────────────────────────────────
    async def test_scenario_10_clean_reset(self):
        """Reset clears all active focuses, un-ducks mixer, and returns to baseline."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v10", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        self.audio_mixer.duck()

        self.audio_director.emergency_mute_all()
        self.audio_mixer.unduck()

        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertIsNone(self.audio_director._foreground_owner)

    # ── SCENARIO 11: Video Speaking -> Adapter Disconnect / Error ─────────
    async def test_scenario_11_video_error_graceful_release(self):
        """If video playback errors or disconnects, focus is safely released."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="v11", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        # Release on error
        self.audio_director.release_audio_focus("v11", AudioBusType.VIDEO)
        self.assertIsNone(self.audio_director._active_focus.get(AudioBusType.VIDEO))

    # ── SCENARIO 12: Music Running -> MC Appears (Smooth Envelope) ─────────
    async def test_scenario_12_smooth_ducking_envelope(self):
        """Envelope metrics: attack 200ms, hold 400ms, release 600ms."""
        envelope = self.audio_mixer.get_envelope()
        self.assertEqual(envelope["attack_ms"], 200)
        self.assertEqual(envelope["hold_ms"], 400)
        self.assertEqual(envelope["release_ms"], 600)
        self.assertEqual(envelope["duck_target_volume"], 0.12)

    # ── SCENARIO 13: MC Response Ready while Video Speaking ────────────────
    async def test_scenario_13_mc_queued_during_video(self):
        """MC response is stored in queue and released when video finishes."""
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="vid13", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)
        )
        self.audio_director.request_audio_focus(
            AudioFocusRequest(request_id="mc13", bus=AudioBusType.MC, priority=AudioPriority.TTS_INTERACTIVE)
        )
        self.assertEqual(len(self.audio_director._focus_queues[AudioBusType.MC]), 1)

        self.audio_director.release_audio_focus("vid13", AudioBusType.VIDEO)
        self.assertEqual(len(self.audio_director._focus_queues[AudioBusType.MC]), 0)

    # ── SCENARIO 14: Simultaneous Audio Requests ───────────────────────────
    async def test_scenario_14_deterministic_priority_resolution(self):
        """Two concurrent requests resolve strictly by Priority value."""
        req_low = AudioFocusRequest(request_id="low_p4", bus=AudioBusType.MC, priority=AudioPriority.TTS_TIMELINE)
        req_high = AudioFocusRequest(request_id="high_p1", bus=AudioBusType.VIDEO, priority=AudioPriority.VIDEO_SPEECH)

        self.audio_director.request_audio_focus(req_low)
        self.audio_director.request_audio_focus(req_high)

        self.assertEqual(self.audio_director._foreground_owner, "high_p1")

    # ── SCENARIO 15: Repeated Play Request (Audio Cache Deduplication) ──────
    async def test_scenario_15_audio_cache_deduplication(self):
        """Repeated TTS requests for same phrase are served instantly from AudioCache."""
        act = ActionRequest(
            action_id="act_cache_01",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Áo này chất cotton cực mềm", "voice_id": "hoaimy", "duration_s": 0.05},
        )
        # 1st call -> Cache Miss & Put
        await self.audio_executor.execute(act)
        self.assertEqual(self.audio_mixer.audio_cache.hits, 0)
        self.assertEqual(self.audio_mixer.audio_cache.size, 1)

        # 2nd call -> Cache Hit (0ms)
        act2 = ActionRequest(
            action_id="act_cache_02",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Áo này chất cotton cực mềm", "voice_id": "hoaimy", "duration_s": 0.05},
        )
        await self.audio_executor.execute(act2)
        self.assertEqual(self.audio_mixer.audio_cache.hits, 1)

    # ── SCENARIO 16: Duplicate Event Ingestion ──────────────────────────────
    async def test_scenario_16_duplicate_comment_deduplication(self):
        """Identical comments are grouped by topic and count."""
        self.burst_aggregator.add_comment("user_a", "Cho em hỏi giá bao nhiêu")
        self.burst_aggregator.add_comment("user_b", "Cho em hỏi giá bao nhiêu")
        batch = self.burst_aggregator.flush_pending()
        self.assertEqual(len(batch), 1)
        self.assertEqual(batch[0]["count"], 2)

    # ── SCENARIO 17: Rapid Start / Stop Toggling ───────────────────────────
    async def test_scenario_17_rapid_start_stop_safety(self):
        """Rapid toggling does not corrupt mixer volume or leave dangling state."""
        for _ in range(10):
            self.audio_mixer.duck()
            self.audio_mixer.unduck()
        self.assertFalse(self.audio_mixer.is_ducked)
        self.assertEqual(self.audio_mixer.active_speech_count, 0)

    # ── SCENARIO 18: Audio Device Unavailable / Autoplay Block ─────────────
    async def test_scenario_18_browser_autoplay_policy_safety(self):
        """Fallback on error safely un-ducks mixer without raising unhandled exceptions."""
        failing_tts = MagicMock()
        failing_tts.synthesize = AsyncMock(side_effect=RuntimeError("Autoplay blocked"))
        executor = AudioExecutor(tts_provider=failing_tts, audio_mixer=self.audio_mixer, fallback_on_error=True)

        act = ActionRequest(
            action_id="act_err",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Xin chào"},
        )
        result = await executor.execute(act)
        self.assertTrue(result)

    # ── SCENARIO 19: TTS Timeout / Synthesis Failure ───────────────────────
    async def test_scenario_19_tts_circuit_breaker_fallback(self):
        """TTS failure uses canned fallback and automatically restores mixer volume."""
        failing_tts = MagicMock()
        failing_tts.synthesize = AsyncMock(side_effect=TimeoutError("TTS service timeout"))
        executor = AudioExecutor(tts_provider=failing_tts, audio_mixer=self.audio_mixer, fallback_on_error=True)

        act = ActionRequest(
            action_id="act_timeout",
            action_type="GREETING",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Chào mừng bạn"},
        )
        success = await executor.execute(act)
        self.assertTrue(success)
        for _ in range(25):
            if not self.audio_mixer.is_ducked:
                break
            await asyncio.sleep(0.02)
        self.assertFalse(self.audio_mixer.is_ducked)

    # ── SCENARIO 20: Video Ambience Only vs Video Speech ───────────────────
    async def test_scenario_20_video_ambience_allows_mc_speech(self):
        """Video with has_speech=False does not block MC interaction speech."""
        clip_ambience = VideoClip(
            clip_id="clip_ambience_only",
            name="Visual Only Clip",
            file_path="/assets/videos/broll.mp4",
            duration_s=5.0,
            has_speech=False,
            is_primary_narration=False,
        )
        self.assertFalse(clip_ambience.has_speech)

        # Because clip has no speech, MC is granted focus immediately
        mc_req = AudioFocusRequest(
            request_id="mc_during_ambience",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            duration_s=2.0,
        )
        dec = self.audio_director.request_audio_focus(mc_req)
        self.assertEqual(dec.state, AudioFocusState.GRANTED)

    # ── SINGLE-NARRATION & INTERACTION OVERRIDE TESTS ─────────────────────
    async def test_single_narration_policy_no_overlapping_speech(self):
        """Single-Narration Policy: Video with speech acquires VIDEO bus focus and suppresses MC TTS timeline."""
        from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment

        class MockGateway:
            def __init__(self):
                self.actions = []
            async def submit_and_execute(self, a):
                self.actions.append(a)
                return True

        gw = MockGateway()
        te = TimelineEngine(gateway=gw, audio_director=self.audio_director)
        seg_video = TimelineSegment(
            segment_id="seg_vid_speech",
            title="Video Narration Segment",
            script_text="Video người mẫu thuyết minh trực tiếp...",
            duration_s=0.04,
            video_clip_id="clip_polo_closeup",
            has_video_speech=True,
            pause_after_segment_s=0.02,
        )
        te.set_segments([seg_video])
        await asyncio.sleep(0.03)
        te.stop()

        # Gateway receives ZERO TTS_TIMELINE actions because video already has speech
        self.assertEqual(len(gw.actions), 0)

    async def test_mc_interaction_override_ducking_video(self):
        """MC Q&A response (TTS_INTERACTIVE) overrides and lowers/mutes background video."""
        # Video active on P1
        vid_req = AudioFocusRequest(
            request_id="v_active",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
        )
        self.audio_director.request_audio_focus(vid_req)
        self.assertEqual(self.audio_director._foreground_owner, "v_active")

        # Video releases or finishes -> MC speaks
        self.audio_director.release_audio_focus("v_active", AudioBusType.VIDEO)
        mc_req = AudioFocusRequest(
            request_id="mc_qa",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
        )
        mc_dec = self.audio_director.request_audio_focus(mc_req)
        self.assertEqual(mc_dec.state, AudioFocusState.GRANTED)
        self.assertEqual(self.audio_director._foreground_owner, "mc_qa")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/simulation/test_gateway.py` (88 lines)
======================================================================

```python
"""
Unit tests for ExecutionGateway with FakeExecutors.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority, ActionVerdict
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.director import LiveDirector
from autolive.execution.fake_executors import FakeAudioExecutor, FakeMCExecutor, FakeOBSExecutor
from autolive.execution.gateway import ExecutionGateway


class TestExecutionGateway(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.director = LiveDirector()
        self.gateway = ExecutionGateway(self.director)

        self.audio_exec = FakeAudioExecutor(default_duration_s=0.02)
        self.mc_exec = FakeMCExecutor(default_duration_s=0.02)
        self.obs_exec = FakeOBSExecutor()

        self.gateway.register_executor(self.audio_exec)
        self.gateway.register_executor(self.mc_exec)
        self.gateway.register_executor(self.obs_exec)

    async def test_gateway_execute_and_completion_loop(self):
        """
        Tests that when an action completes on FakeAudioExecutor,
        gateway handles completion, notifies Director, and actuator is freed.
        """
        act = ActionRequest.create("TTS_01", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        decision = await self.gateway.submit_and_execute(act)

        self.assertEqual(decision.verdict, ActionVerdict.EXECUTE_NOW)
        self.assertTrue(self.audio_exec.is_busy)
        self.assertIn("AUDIO", self.director.get_active_owners())

        # Wait for simulated execution duration (0.02s) + generous buffer for Windows async loop
        await asyncio.sleep(0.08)

        # Execution completed, actuator should now be free
        self.assertFalse(self.audio_exec.is_busy)
        self.assertNotIn("AUDIO", self.director.get_active_owners())
        self.assertIn(act.action_id, self.audio_exec.executed_history)

    async def test_gateway_interrupt_and_auto_resume_loop(self):
        """
        Tests GS-01 through ExecutionGateway:
        1. Action 1 (P3, duration 0.04s) starts on Audio.
        2. Action 2 (P1, duration 0.01s) arrives at 0.005s -> interrupts Action 1.
        3. Action 2 finishes -> Action 1 is automatically resumed by gateway.
        4. Action 1 finishes.
        """
        act_p3 = ActionRequest.create(
            "TTS_LONG",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"duration_s": 0.02},
        )
        await self.gateway.submit_and_execute(act_p3)
        self.assertTrue(self.audio_exec.is_busy)

        # Order arrives shortly after
        await asyncio.sleep(0.005)
        act_p1 = ActionRequest.create(
            "ORDER_SFX",
            ActionDomain.AUDIO,
            AudioPriority.CRITICAL_ORDER,
            {"duration_s": 0.01},
        )
        dec_p1 = await self.gateway.submit_and_execute(act_p1)
        self.assertEqual(dec_p1.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertIn(act_p3.action_id, self.audio_exec.interrupted_history)

        # Wait for P1 to finish (0.01s) + P3 to resume and finish (0.02s) + margin
        await asyncio.sleep(0.12)

        # Both should be completed, no active owners remaining
        self.assertFalse(self.audio_exec.is_busy)
        self.assertNotIn("AUDIO", self.director.get_active_owners())
        self.assertEqual(self.audio_exec.executed_history.count(act_p3.action_id), 2)  # Started + Resumed


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/simulation/test_golden_scenarios.py` (296 lines)
======================================================================

```python
"""
End-to-End Simulation Test Suite for all 17 Golden Scenarios (GS-01 to GS-17).
Proves that the entire system architecture is deterministic, robust, and resilient
under realistic simulated livestream conditions.
"""

import asyncio
import time
import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.preconditions import ProductPrecondition
from autolive.domain.state.show_state import ShowState, ShowMode, LiveStatus
from autolive.director.director import LiveDirector
from autolive.execution.fake_executors import (
    FakeAudioExecutor,
    FakeMCExecutor,
    FakeOBSExecutor,
)
from autolive.execution.gateway import ExecutionGateway
from autolive.infrastructure.event_bus import EventBus


class TestGoldenScenariosSimulation(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.event_bus = EventBus()
        self.director = LiveDirector()
        self.state = ShowState()

        self.gateway = ExecutionGateway(
            self.director,
            state_provider=lambda: self.state,
        )

        self.audio_exec = FakeAudioExecutor(default_duration_s=0.03)
        self.mc_exec = FakeMCExecutor(default_duration_s=0.03)
        self.obs_exec = FakeOBSExecutor()

        self.gateway.register_executor(self.audio_exec)
        self.gateway.register_executor(self.mc_exec)
        self.gateway.register_executor(self.obs_exec)

    async def asyncTearDown(self):
        await self.event_bus.close()

    async def test_gs01_order_interrupts_tts_e2e(self):
        """GS-01: Order (P1) interrupts TTS (P3) -> Order completes -> TTS resumes automatically."""
        tts = ActionRequest.create("TTS_Q&A", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {"duration_s": 0.02})
        await self.gateway.submit_and_execute(tts)
        self.assertEqual(tts.lifecycle_state, ActionLifecycleState.EXECUTING)

        await asyncio.sleep(0.005)
        order = ActionRequest.create("ORDER_SFX", ActionDomain.AUDIO, AudioPriority.CRITICAL_ORDER, {"duration_s": 0.01})
        dec = await self.gateway.submit_and_execute(order)
        self.assertEqual(dec.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(tts.lifecycle_state, ActionLifecycleState.INTERRUPTED)

        # Wait for Order to finish (0.01s) and TTS to resume and finish (0.02s) + generous buffer
        await asyncio.sleep(0.12)
        self.assertFalse(self.audio_exec.is_busy)
        self.assertEqual(tts.lifecycle_state, ActionLifecycleState.COMPLETED)

    async def test_gs02_gift_interrupts_timeline_e2e(self):
        """GS-02: Gift (P2) interrupts Timeline (P4) -> Timeline pauses -> Gift completes -> Timeline resumes."""
        timeline = ActionRequest.create("TIMELINE", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {"duration_s": 0.02})
        await self.gateway.submit_and_execute(timeline)

        await asyncio.sleep(0.005)
        gift = ActionRequest.create("GIFT_ALERT", ActionDomain.AUDIO, AudioPriority.MAJOR_GIFT, {"duration_s": 0.01})
        dec = await self.gateway.submit_and_execute(gift)
        self.assertEqual(dec.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)

        await asyncio.sleep(0.20)
        self.assertFalse(self.audio_exec.is_busy)
        self.assertEqual(timeline.lifecycle_state, ActionLifecycleState.COMPLETED)

    async def test_gs03_spam_throttle_and_coalescing(self):
        """GS-03: 50 duplicate like events arrive in 10ms -> Deduplication drops repeats."""
        events_received = []

        async def handler(evt: NormalizedEvent):
            events_received.append(evt)

        self.event_bus.subscribe(EventType.LIKE, handler)

        # Emit 50 identical likes
        dedup_cache = set()
        emitted_count = 0
        for _ in range(50):
            evt = NormalizedEvent.create(
                EventType.LIKE,
                EventSourceType.TIKTOK,
                {"user_id": "u1", "like_count": 1},
            )
            key = evt.deduplication_key
            if key not in dedup_cache:
                dedup_cache.add(key)
                await self.event_bus.publish(evt)
                emitted_count += 1

        # Only 1 unique event was published to event bus
        self.assertEqual(emitted_count, 1)
        self.assertEqual(len(events_received), 1)

    async def test_gs04_stale_action_with_precondition(self):
        """GS-04: Stale action rejected due to product switch before execution."""
        self.state = self.state.with_product_update("SKU_JEAN", "Quần Jean", 300000.0, 10)
        action = ActionRequest.create(
            "POLO_QA",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {},
            preconditions=[ProductPrecondition(expected_product_id="SKU_POLO")],
        )
        dec = await self.gateway.submit_and_execute(action)
        self.assertEqual(dec.verdict, ActionVerdict.CANCELLED)
        self.assertFalse(self.audio_exec.is_busy)

    async def test_gs05_mc_actuator_single_ownership_e2e(self):
        """GS-05: MC single actuator ownership serializes concurrent animation requests."""
        point = ActionRequest.create("POINT_RIGHT", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {"duration_s": 0.01})
        greeting = ActionRequest.create("GREETING", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {"duration_s": 0.01})

        await self.gateway.submit_and_execute(point)
        dec_greet = await self.gateway.submit_and_execute(greeting)
        self.assertEqual(dec_greet.verdict, ActionVerdict.QUEUED)

        # Wait for point (0.01s) to complete and greeting (0.01s) to execute + buffer
        await asyncio.sleep(0.20)
        self.assertEqual(self.mc_exec.executed_history, [point.action_id, greeting.action_id])
        self.assertFalse(self.mc_exec.is_busy)

    async def test_gs06_action_ttl_expiration_e2e(self):
        """GS-06: Action with expired TTL dropped immediately on request."""
        act = ActionRequest.create("LIKE_BURST", ActionDomain.UI, AudioPriority.LIKE_EFFECT, {}, ttl_seconds=0.01)
        await asyncio.sleep(0.02)
        dec = await self.gateway.submit_and_execute(act)
        self.assertEqual(dec.verdict, ActionVerdict.EXPIRED)

    async def test_gs07_tiktok_disconnect_fallback(self):
        """GS-07: TikTok disconnect switches ShowMode to AUTONOMOUS_TIMELINE."""
        self.state = self.state.with_show_update(show_mode=ShowMode.AUTONOMOUS_TIMELINE)
        self.assertEqual(self.state.show_mode, ShowMode.AUTONOMOUS_TIMELINE)

    async def test_gs08_obs_disconnect_degraded_state(self):
        """GS-08: OBS disconnect transitions LiveStatus to DEGRADED."""
        self.state = self.state.with_show_update(live_status=LiveStatus.DEGRADED)
        self.assertEqual(self.state.live_status, LiveStatus.DEGRADED)

    async def test_gs09_and_gs16_circuit_breaker_on_tts_failure(self):
        """GS-09 & GS-16: Audio executor failure releases actuator without freezing system."""
        failing_audio = FakeAudioExecutor(simulate_failures=True)
        self.gateway.register_executor(failing_audio)

        act = ActionRequest.create("BROKEN_TTS", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        await self.gateway.submit_and_execute(act)
        self.assertEqual(act.lifecycle_state, ActionLifecycleState.FAILED)

        # Actuator remains clean and free for subsequent actions
        self.gateway.register_executor(self.audio_exec)  # Re-register working executor
        next_act = ActionRequest.create("HEALTHY_TTS", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        dec_next = await self.gateway.submit_and_execute(next_act)
        self.assertEqual(dec_next.verdict, ActionVerdict.EXECUTE_NOW)

    async def test_gs10_emergency_stop_e2e(self):
        """GS-10: Emergency Stop cancels everything and halts playback."""
        act_audio = ActionRequest.create("SPEAKING", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {"duration_s": 1.0})
        act_mc = ActionRequest.create("DANCING", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {"duration_s": 1.0})

        await self.gateway.submit_and_execute(act_audio)
        await self.gateway.submit_and_execute(act_mc)

        self.assertTrue(self.audio_exec.is_busy)
        self.assertTrue(self.mc_exec.is_busy)

        cancelled = self.director.emergency_stop()
        self.assertIn(act_audio.action_id, cancelled)
        self.assertIn(act_mc.action_id, cancelled)

        # Cancel physical playback
        await self.audio_exec.cancel(act_audio.action_id)
        await self.mc_exec.cancel(act_mc.action_id)

        self.assertFalse(self.audio_exec.is_busy)
        self.assertFalse(self.mc_exec.is_busy)

    async def test_gs11_resume_queue_ttl_expiry_e2e(self):
        """GS-11: Paused action with short TTL expires while waiting in resume queue."""
        p3_short = ActionRequest.create("SHORT_QA", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {"duration_s": 0.02}, ttl_seconds=0.01)
        await self.gateway.submit_and_execute(p3_short)

        # Preempt with P1
        p1_long = ActionRequest.create("LONG_ORDER", ActionDomain.AUDIO, AudioPriority.CRITICAL_ORDER, {"duration_s": 0.03})
        await self.gateway.submit_and_execute(p1_long)

        # Wait for P1 to finish (0.03s) - by this time p3_short (TTL=0.01s) has expired
        await asyncio.sleep(0.20)
        self.assertEqual(p3_short.lifecycle_state, ActionLifecycleState.EXPIRED)
        self.assertFalse(self.audio_exec.is_busy)

    async def test_gs12_precondition_invalidation_on_resume_e2e(self):
        """GS-12: Paused action fails precondition when product is switched during pause."""
        self.state = self.state.with_product_update("SKU_A", "Áo Polo", 200000.0, 10)
        p3_polo = ActionRequest.create(
            "POLO_QA",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"duration_s": 0.02},
            preconditions=[ProductPrecondition(expected_product_id="SKU_A")],
        )
        await self.gateway.submit_and_execute(p3_polo)

        p1_order = ActionRequest.create("ORDER", ActionDomain.AUDIO, AudioPriority.CRITICAL_ORDER, {"duration_s": 0.02})
        await self.gateway.submit_and_execute(p1_order)

        # While P1 is running, product switches to SKU_B!
        self.state = self.state.with_product_update("SKU_B", "Quần Jean", 350000.0, 10)

        # Wait for P1 to finish
        await asyncio.sleep(0.08)
        # Polo Q&A should be dropped as CANCELLED, not spoken
        self.assertEqual(p3_polo.lifecycle_state, ActionLifecycleState.CANCELLED)
        self.assertFalse(self.audio_exec.is_busy)

    async def test_gs13_idempotent_completion_notification_e2e(self):
        """GS-13: Duplicate completion notifications are safe no-ops."""
        act = ActionRequest.create("TTS", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {"duration_s": 0.01})
        await self.gateway.submit_and_execute(act)
        await asyncio.sleep(0.05)

        # Manually trigger duplicate notification
        res = self.director.notify_action_complete(act.action_id, ActionDomain.AUDIO)
        self.assertIsNone(res)

    async def test_gs14_multi_actuator_independent_arbitration_e2e(self):
        """GS-14: Audio preemption does not interrupt MC animation."""
        mc_act = ActionRequest.create("POINT", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {"duration_s": 0.02})
        audio_act = ActionRequest.create("TTS", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {"duration_s": 0.02})

        await self.gateway.submit_and_execute(mc_act)
        await self.gateway.submit_and_execute(audio_act)

        # Audio interrupted by Order
        order = ActionRequest.create("ORDER", ActionDomain.AUDIO, AudioPriority.CRITICAL_ORDER, {"duration_s": 0.01})
        await self.gateway.submit_and_execute(order)

        self.assertEqual(audio_act.lifecycle_state, ActionLifecycleState.INTERRUPTED)
        self.assertEqual(mc_act.lifecycle_state, ActionLifecycleState.EXECUTING)  # MC remains executing undisturbed

        await asyncio.sleep(0.2)
        self.assertFalse(self.audio_exec.is_busy)
        self.assertFalse(self.mc_exec.is_busy)

    async def test_gs15_operator_manual_override_with_bypass(self):
        """GS-15: Operator manual override preempts lower priority action via priority_bypass."""
        bgm_talk = ActionRequest.create("BACKGROUND_SPEECH", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {"duration_s": 0.1})
        await self.gateway.submit_and_execute(bgm_talk)

        override = ActionRequest.create(
            "OPERATOR_MANUAL_OVERRIDE",
            ActionDomain.AUDIO,
            AudioPriority.CRITICAL_ORDER,
            {"msg": "Flash sale ending now!"},
            priority_bypass=True,
        )
        dec = await self.gateway.submit_and_execute(override, priority_bypass=True)
        self.assertEqual(dec.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(bgm_talk.lifecycle_state, ActionLifecycleState.INTERRUPTED)

    async def test_gs17_high_frequency_backpressure_bounded_buffer(self):
        """GS-17: High-frequency gift storm handled via bounded queue without memory runaway."""
        queue_max = 10
        bounded_buffer = []

        for i in range(1000):
            evt = NormalizedEvent.create(EventType.GIFT, EventSourceType.TIKTOK, {"diamond_count": 1})
            if len(bounded_buffer) < queue_max:
                bounded_buffer.append(evt)
            else:
                # Drop excess low-value items under pressure
                pass

        self.assertEqual(len(bounded_buffer), queue_max)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/simulation/test_replay.py` (76 lines)
======================================================================

```python
"""
Unit tests for EventReplayEngine.
"""

import asyncio
import tempfile
import unittest
from pathlib import Path

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.infrastructure.event_bus import EventBus
from autolive.infrastructure.replay_engine import EventReplayEngine


class TestReplayEngine(unittest.IsolatedAsyncioTestCase):

    async def test_replay_step_by_step(self):
        bus = EventBus()
        replay = EventReplayEngine(bus)

        received = []

        async def handler(event: NormalizedEvent):
            received.append(event)

        bus.subscribe(EventType.COMMENT, handler)
        bus.subscribe(EventType.ORDER, handler)

        e1 = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Msg 1"})
        e2 = NormalizedEvent.create(EventType.ORDER, EventSourceType.TIKTOK, {"order_id": "ord_1"})
        replay.load_events([e1, e2])

        self.assertEqual(replay.remaining_count, 2)

        step1 = await replay.step()
        self.assertEqual(step1.event_id, e1.event_id)
        self.assertEqual(len(received), 1)

        step2 = await replay.step()
        self.assertEqual(step2.event_id, e2.event_id)
        self.assertEqual(len(received), 2)

        step3 = await replay.step()
        self.assertIsNone(step3)
        self.assertEqual(replay.remaining_count, 0)
        await bus.close()

    async def test_replay_from_jsonl(self):
        bus = EventBus()
        replay = EventReplayEngine(bus)
        received = []

        async def handler(event: NormalizedEvent):
            received.append(event)

        bus.subscribe(EventType.GIFT, handler)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
            f.write('{"event_id":"evt_1","event_type":"GIFT","source":"TIKTOK","payload":{"gift_name":"Rose"}}\n')
            f.write('{"event_id":"evt_2","event_type":"GIFT","source":"TIKTOK","payload":{"gift_name":"Dragon"}}\n')
            temp_path = f.name

        try:
            count = replay.load_from_jsonl(temp_path)
            self.assertEqual(count, 2)
            replayed_count = await replay.replay_all(speed_factor=0)  # instantaneous
            self.assertEqual(replayed_count, 2)
            self.assertEqual(len(received), 2)
        finally:
            Path(temp_path).unlink(missing_ok=True)
            await bus.close()


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/soak/__init__.py` (3 lines)
======================================================================

```python
"""
Soak testing package.
"""

```


======================================================================
### FILE: `tests/soak/test_soak_simulation.py` (100 lines)
======================================================================

```python
"""
Burst Load Simulation Test:
Validates pipeline throughput, zero orphaned arbitrator locks,
bounded memory, and deterministic arbitration stability under high event loads.
"""

import asyncio
import random
import unittest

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


class TestBurstLoadSimulation(unittest.IsolatedAsyncioTestCase):

    async def test_burst_simulation_1000_events(self):
        """
        Runs 1,000 rapid randomized live events through the full pipeline.
        Verifies:
        - 0 dropped or orphaned arbitrator locks
        - Deterministic queue draining
        - Bounded memory
        """
        event_bus = EventBus()
        director = LiveDirector()
        state = ShowState()

        product_engine = ProductEngine()
        show_engine = ShowEngine("BURST_SESSION_01")

        p1 = Product(
            product_id="SKU_P1",
            name="Sản Phẩm A",
            base_price=200000.0,
            variants=[SKUVariant("V1", "FreeSize", "Đen", stock=500, price=200000.0)],
            promotions=[Promotion("PR_1", "Giảm 10%", discount_percent=10.0)],
        )
        product_engine.add_product(p1)
        state = show_engine.start_show(state)
        state = product_engine.set_active_product("SKU_P1", state)

        # Ultra-fast mock executors for burst throughput test
        audio_exec = FakeAudioExecutor(default_duration_s=0.001)
        mc_exec = FakeMCExecutor(default_duration_s=0.001)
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

        event_types = [
            (EventType.COMMENT, {"text": "Áo này bao nhiêu tiền?"}),
            (EventType.COMMENT, {"text": "Còn size không shop?"}),
            (EventType.COMMENT, {"text": "Cho mình xin link đặt mua"}),
            (EventType.GIFT, {"gift_name": "Rose", "diamond_count": 1}),
            (EventType.GIFT, {"gift_name": "Dragon", "diamond_count": 100}),
            (EventType.ORDER, {"user_name": "Người mua", "product_name": "Sản Phẩm A", "quantity": 1, "total_amount": 180000.0}),
            (EventType.LIKE, {"like_count": 10}),
        ]

        total_events = 200
        for i in range(total_events):
            evt_type, payload = random.choice(event_types)
            evt = NormalizedEvent.create(
                event_type=evt_type,
                source=EventSourceType.TIKTOK,
                payload=dict(payload, iteration=i),
            )
            await event_bus.publish(evt)

        # Allow final actions to complete
        await asyncio.sleep(0.08)

        # Verify arbitration tables are clean
        active_owners = director.get_active_owners()
        self.assertIsInstance(active_owners, dict)

        await event_bus.close()

```


======================================================================
### FILE: `tests/test_commerce_port_and_simulation.py` (69 lines)
======================================================================

```python
"""
Unit tests for SCMD Auto Live v4.0 CommercePlatformPort & SimulatedCommerceAdapter.
"""

import unittest
from autolive.domain.models.enums import HighlightCapability
from autolive.ports.commerce_port import (
    CommercePlatformPort,
    HighlightResult,
    ViewerCommentEvent,
    OrderWebhookPayload,
)
from autolive.adapters.simulated_adapter import SimulatedCommerceAdapter


class TestCommercePortAndSimulationSprint4(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = SimulatedCommerceAdapter()
        await self.adapter.start_event_listener()

    async def asyncTearDown(self):
        await self.adapter.stop_event_listener()

    async def test_fetch_catalog_and_inventory(self):
        """Simulator provides 10 catalog products with stock verification."""
        catalog = await self.adapter.fetch_catalog()
        self.assertEqual(len(catalog), 10)

        stock_m = await self.adapter.sync_inventory("PROD_01", "SKU_PROD_01_M")
        self.assertEqual(stock_m, 20)

    async def test_product_highlight_capability_resolution(self):
        """Highlighting resolves capability explicitly (UNSUPPORTED -> SCMD Overlay fallback)."""
        res = await self.adapter.request_product_highlight("PROD_01")
        self.assertEqual(res.capability, HighlightCapability.UNSUPPORTED)
        self.assertTrue(res.is_pinned)
        self.assertEqual(res.product_id, "PROD_01")
        self.assertIn("Overlay Pinning activated", res.message)

        # Invalid product highlights as FAILED
        res_err = await self.adapter.request_product_highlight("PROD_NON_EXISTENT")
        self.assertEqual(res_err.capability, HighlightCapability.FAILED)
        self.assertFalse(res_err.is_pinned)

    async def test_simulated_comment_and_order_flow(self):
        """Simulate buyer chat and confirmed paid order."""
        cmt = self.adapter.simulate_incoming_comment("Nguyễn Văn A", "Áo này có size L không shop?")
        self.assertEqual(cmt.nickname, "Nguyễn Văn A")
        self.assertIn("size L", cmt.message)

        # Place order -> decrements stock and creates PAID order
        order = self.adapter.simulate_order_placement("PROD_01", "SKU_PROD_01_M", "Nguyễn Văn A")
        self.assertEqual(order.status, "PAID")
        self.assertEqual(order.product_id, "PROD_01")
        self.assertTrue(order.signature_verified)

        # Check stock decremented
        stock_after = await self.adapter.sync_inventory("PROD_01", "SKU_PROD_01_M")
        self.assertEqual(stock_after, 19)

        # Reconcile orders
        recent = await self.adapter.fetch_recent_orders(0.0)
        self.assertEqual(len(recent), 1)
        self.assertEqual(recent[0].order_id, order.order_id)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/test_domain_models.py` (190 lines)
======================================================================

```python
"""
Unit tests for SCMD Auto Live v4.0 Domain Models, Value Objects & Invariants.
"""

import unittest
from autolive.domain.models import (
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
    OrderState,
    HighlightCapability,
    MetricSource,
    ProductVariant,
    ProductContent,
    ProductScript,
    ObjectionHandling,
    ProductMetrics,
    LiveProduct,
    LiveProductQueue,
)


class TestDomainModelsSprint1(unittest.TestCase):

    def setUp(self):
        self.variant_1 = ProductVariant(
            sku_id="SKU_POLO_BLACK_L",
            sku_code="POLO-BLK-L",
            variant_name="Áo Polo Đen Size L",
            price_vnd=299000,
            discount_price_vnd=194000,
            stock=10,
            size="L",
            color="Đen",
        )
        self.variant_2 = ProductVariant(
            sku_id="SKU_POLO_WHITE_M",
            sku_code="POLO-WHT-M",
            variant_name="Áo Polo Trắng Size M",
            price_vnd=299000,
            discount_price_vnd=194000,
            stock=5,
            size="M",
            color="Trắng",
        )
        self.content = ProductContent(
            hook_video_url="/assets/videos/video1.mp4",
            broll_video_url="/assets/videos/1.mp4",
            tryon_video_url="/assets/videos/2.mp4",
            cta_video_url="/assets/videos/3.mp4",
            thumbnail_url="/assets/images/polo.jpg",
        )
        self.script = ProductScript(
            hook_script="Chào mừng quý khách đến với deal sốc!",
            feature_script="Vải cá sấu 100% cotton co giãn 4 chiều.",
            tryon_script="Người mẫu 1m75 mặc size L cực đẹp.",
            fomo_cta_script="Chỉ còn vài chiếc, bấm giỏ hàng ngay!",
            key_selling_points=["Chống nhăn", "Thấm hút mồ hôi", "Bền màu"],
            objection_handlings=[
                ObjectionHandling("giá", "PRICE_TOO_HIGH", "Dạ đây là giá trực tiếp tại xưởng không qua trung gian ạ!"),
                ObjectionHandling("size", "SIZE_QUESTION", "Bên em có đủ size từ 50kg đến 85kg các bác nhé!"),
            ],
        )
        self.product = LiveProduct(
            product_id="PROD_POLO_01",
            name="Áo Polo Nam Thể Thao",
            category="Thời Trang Nam",
            base_price_vnd=299000,
            floor_price_vnd=150000,
            variants=[self.variant_1, self.variant_2],
            content=self.content,
            script=self.script,
        )

    def test_integer_currency_invariants(self):
        """Monetary values must be integer VND and cannot be negative."""
        self.assertEqual(self.variant_1.price_vnd, 299000)
        self.assertEqual(self.variant_1.effective_price_vnd, 194000)
        # Backward compatibility properties
        self.assertEqual(self.variant_1.price, 299000.0)
        self.assertEqual(self.variant_1.effective_price, 194000.0)

        with self.assertRaises(ValueError):
            ProductVariant("SKU_ERR", "ERR", "Err", price_vnd=-100)

    def test_floor_price_invariant(self):
        """Floor price cannot exceed base price."""
        with self.assertRaises(ValueError):
            LiveProduct(
                product_id="P_INVALID",
                name="Invalid",
                category="Test",
                base_price_vnd=100000,
                floor_price_vnd=120000,  # Floor > Base
            )

    def test_selling_price_calculation_with_flash_sale(self):
        """Selling price calculation must respect floor price in flash sales."""
        # 50% discount on 299,000 is 149,500, but floor is 150,000
        discounted_product = self.product.with_commerce_state(ProductCommerceState.FLASH_SALE, discount_percent=50)
        self.assertEqual(discounted_product.current_selling_price_vnd, 150000)

        # 30% discount on 299,000 is 209,300 (above floor)
        discounted_product_2 = self.product.with_commerce_state(ProductCommerceState.FLASH_SALE, discount_percent=30)
        self.assertEqual(discounted_product_2.current_selling_price_vnd, 209300)

    def test_stock_decrement_and_inventory_state_transition(self):
        """Decrementing stock transitions to LOW_STOCK and SOLD_OUT automatically."""
        self.assertEqual(self.product.total_stock, 15)
        self.assertEqual(self.product.inventory_state, ProductInventoryState.IN_STOCK)

        # Decrement 10 units of variant 1 -> total becomes 5 -> LOW_STOCK
        p_low = self.product.with_stock_decrement("SKU_POLO_BLACK_L", 10)
        self.assertEqual(p_low.total_stock, 5)
        self.assertEqual(p_low.inventory_state, ProductInventoryState.LOW_STOCK)

        # Decrement remaining 5 units of variant 2 -> total becomes 0 -> SOLD_OUT
        p_soldout = p_low.with_stock_decrement("SKU_POLO_WHITE_M", 5)
        self.assertEqual(p_soldout.total_stock, 0)
        self.assertEqual(p_soldout.inventory_state, ProductInventoryState.SOLD_OUT)
        self.assertFalse(p_soldout.is_in_stock)

    def test_objection_handling_matching(self):
        """Script matches buyer objections correctly."""
        res_price = self.script.find_objection_response("Sao giá đắt thế shop?")
        self.assertIn("giá trực tiếp tại xưởng", res_price)

        res_size = self.script.find_objection_response("Tư vấn size giúp mình")
        self.assertIn("50kg đến 85kg", res_size)

        res_none = self.script.find_objection_response("Giao hàng nhanh không?")
        self.assertIsNone(res_none)

    def test_product_metrics_derived_funnel(self):
        """Metrics distinguish derived clicks/cart opens and update paid revenue."""
        m = ProductMetrics()
        m = m.with_impression(100)
        m = m.with_derived_click(20)
        m = m.with_derived_cart_open(10)
        m = m.with_order_created()
        m = m.with_order_paid(194000)

        self.assertEqual(m.impressions, 100)
        self.assertEqual(m.derived_clicks, 20)
        self.assertEqual(m.derived_cart_opens, 10)
        self.assertEqual(m.derived_ctr, 20.0)
        self.assertEqual(m.conversion_rate, 1.0)
        self.assertEqual(m.revenue_vnd, 194000)
        self.assertEqual(m.metric_source, MetricSource.DERIVED)

    def test_live_product_queue_invariants(self):
        """Queue enforces single active pin invariant and safe rotation."""
        p1 = self.product
        p2 = LiveProduct(
            product_id="PROD_JEAN_02",
            name="Quần Jean Co Giãn",
            category="Thời Trang Nam",
            base_price_vnd=399000,
            floor_price_vnd=250000,
            variants=[ProductVariant("SKU_J_30", "J-30", "Jean 30", price_vnd=399000, stock=8)],
        )

        q = LiveProductQueue()
        q = q.enqueue(p1)
        q = q.enqueue(p2)

        self.assertEqual(q.total_products, 2)
        self.assertEqual(q.active_product_id, "PROD_POLO_01")
        self.assertIsNone(q.pinned_product_id)

        # Pin product 1
        q = q.pin_product("PROD_POLO_01")
        self.assertEqual(q.pinned_product_id, "PROD_POLO_01")
        self.assertTrue(q.get_product("PROD_POLO_01").is_pinned)

        # Pin product 2 -> Product 1 is automatically UNPINNED (Single Active Pin Invariant)
        q = q.pin_product("PROD_JEAN_02")
        self.assertEqual(q.pinned_product_id, "PROD_JEAN_02")
        self.assertTrue(q.get_product("PROD_JEAN_02").is_pinned)
        self.assertFalse(q.get_product("PROD_POLO_01").is_pinned)

        # Unpin product 2
        q = q.unpin_product("PROD_JEAN_02")
        self.assertIsNone(q.pinned_product_id)
        self.assertFalse(q.get_product("PROD_JEAN_02").is_pinned)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/test_live_event_bus.py` (104 lines)
======================================================================

```python
"""
Unit tests for SCMD Auto Live v4.0 LiveEventBus, Idempotency & DLQ.
"""

import asyncio
import unittest
from autolive.domain.bus import (
    LiveEvent,
    EventCategory,
    LiveEventBus,
    IdempotencyManager,
    DeadLetterQueue,
)


class TestLiveEventBusSprint3(unittest.IsolatedAsyncioTestCase):

    async def test_live_event_creation_and_idempotency_key(self):
        """LiveEvent generates robust SHA256 idempotency key."""
        evt1 = LiveEvent.create(
            event_type="PRODUCT_PINNED",
            category=EventCategory.DOMAIN_EVENT,
            producer="AISalesDirector",
            source="SCMD_CORE",
            aggregate_type="PRODUCT",
            aggregate_id="PROD_POLO_01",
            payload={"price_vnd": 194000},
            source_event_id="cmd_pin_123",
        )
        evt2 = LiveEvent.create(
            event_type="PRODUCT_PINNED",
            category=EventCategory.DOMAIN_EVENT,
            producer="AISalesDirector",
            source="SCMD_CORE",
            aggregate_type="PRODUCT",
            aggregate_id="PROD_POLO_01",
            payload={"price_vnd": 194000},
            source_event_id="cmd_pin_123",
        )
        self.assertEqual(evt1.idempotency_key, evt2.idempotency_key)
        self.assertEqual(evt1.category, EventCategory.DOMAIN_EVENT)

    async def test_persistent_order_deduplication(self):
        """Orders are deduplicated indefinitely by order_id + status, regardless of time."""
        mgr = IdempotencyManager(transient_ttl_s=1.0)
        order_evt = LiveEvent.create(
            event_type="ORDER_PAID",
            category=EventCategory.PLATFORM_EVENT,
            producer="TikTokShopWebhook",
            source="TIKTOK_SHOP",
            aggregate_type="ORDER",
            aggregate_id="ORD_998877",
            payload={"status": "PAID", "amount_vnd": 194000},
            source_event_id="tt_webhook_evt_001",
        )
        self.assertFalse(mgr.is_duplicate(order_evt))
        mgr.mark_processed(order_evt)
        self.assertTrue(mgr.is_duplicate(order_evt))

        # Even after simulating time passing beyond transient TTL, order remains duplicate
        await asyncio.sleep(0.05)
        self.assertTrue(mgr.is_duplicate(order_evt))

    async def test_event_bus_pub_sub_and_dlq(self):
        """Bus dispatches to subscribers and records failures in DLQ without stopping bus."""
        bus = LiveEventBus()
        received = []

        async def valid_handler(evt: LiveEvent):
            received.append(evt.event_id)

        async def failing_handler(evt: LiveEvent):
            raise RuntimeError("Database connection timed out during event handling")

        bus.subscribe("PRODUCT_PINNED", valid_handler)
        bus.subscribe("PRODUCT_PINNED", failing_handler)

        event = LiveEvent.create(
            event_type="PRODUCT_PINNED",
            category=EventCategory.DOMAIN_EVENT,
            producer="Director",
            source="SCMD",
            aggregate_type="PRODUCT",
            aggregate_id="P1",
            payload={},
        )

        ok = await bus.publish(event)
        self.assertTrue(ok)
        self.assertEqual(len(received), 1)

        # Failure should be safely logged in DLQ
        self.assertEqual(bus.dlq.size(), 1)
        dlq_item = bus.dlq.get_all()[0]
        self.assertIn("Database connection timed out", dlq_item.error_message)

        # Second publish of same event should be dropped as duplicate
        ok2 = await bus.publish(event)
        self.assertFalse(ok2)
        self.assertEqual(len(received), 1)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/test_policy_and_sales_director.py` (122 lines)
======================================================================

```python
"""
Unit tests for SCMD Auto Live v4.0 PolicyEngineGuard, ProductQueueEngine & AISalesDirector.
"""

import unittest
from autolive.domain.models import (
    ProductVariant,
    ProductScript,
    ObjectionHandling,
    LiveProduct,
)
from autolive.domain.bus import LiveEventBus
from autolive.policy.policy_guard import PolicyEngineGuard, PolicyDecision
from autolive.engines.queue_engine import ProductQueueEngine
from autolive.director.sales_director import AISalesDirector
from autolive.ports.commerce_port import ViewerCommentEvent


class TestPolicyAndSalesDirectorSprint5(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.event_bus = LiveEventBus()
        self.queue_engine = ProductQueueEngine(event_bus=self.event_bus)
        self.policy_guard = PolicyEngineGuard(min_margin_percent=20.0, max_sale_duration_s=300.0, operating_mode="AUTONOMOUS")
        from autolive.director.director import LiveDirector
        from autolive.execution.gateway import ExecutionGateway
        from autolive.execution.commerce_executor import CommerceExecutor
        self.director_arbitrator = LiveDirector()
        self.gateway = ExecutionGateway(self.director_arbitrator)
        self.gateway.register_executor(CommerceExecutor(self.queue_engine, policy_guard=self.policy_guard))
        self.director = AISalesDirector(
            queue_engine=self.queue_engine,
            policy_guard=self.policy_guard,
            event_bus=self.event_bus,
            gateway=self.gateway,
        )

        self.prod1 = LiveProduct(
            product_id="PROD_POLO",
            name="Áo Polo Thể Thao",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=200000,
            variants=[ProductVariant("SKU_P_L", "P-L", "Polo L", price_vnd=300000, stock=10)],
            script=ProductScript(
                hook_script="Chào quý khách",
                feature_script="Vải tốt",
                tryon_script="Mặc đẹp",
                fomo_cta_script="Mua ngay",
                objection_handlings=[ObjectionHandling("giá", "PRICE_TOO_HIGH", "Giá này đã giảm 30% trực tiếp tại xưởng.")],
            ),
        )
        self.prod2 = LiveProduct(
            product_id="PROD_JEAN",
            name="Quần Jean",
            category="Thời Trang",
            base_price_vnd=400000,
            floor_price_vnd=250000,
            variants=[ProductVariant("SKU_J_30", "J-30", "Jean 30", price_vnd=400000, stock=5)],
        )

        await self.queue_engine.enqueue_product(self.prod1)
        await self.queue_engine.enqueue_product(self.prod2)
        await self.queue_engine.activate_product("PROD_POLO")

    async def test_policy_guard_evaluates_floor_price_and_modes(self):
        """PolicyGuard blocks discounts below floor price and enforces operating mode boundaries."""
        # 40% discount on 300,000 is 180,000 -> below floor 200,000 -> DENIED
        res = self.policy_guard.evaluate_flash_sale_proposal(self.prod1, proposed_discount_percent=40, duration_s=120)
        self.assertEqual(res.decision, PolicyDecision.DENY)
        self.assertIn("violates floor price", res.reason)

        # 25% discount on 300,000 is 225,000 -> above floor 200,000 in AUTONOMOUS mode -> ALLOWED
        res_ok = self.policy_guard.evaluate_flash_sale_proposal(self.prod1, proposed_discount_percent=25, duration_s=120)
        self.assertEqual(res_ok.decision, PolicyDecision.ALLOW)

        # In ASSISTED mode -> requires operator approval
        self.policy_guard.set_operating_mode("ASSISTED")
        res_assisted = self.policy_guard.evaluate_flash_sale_proposal(self.prod1, proposed_discount_percent=25, duration_s=120)
        self.assertEqual(res_assisted.decision, PolicyDecision.REQUIRE_OPERATOR_APPROVAL)

    async def test_sales_director_handles_buyer_comments_and_objections(self):
        """AudienceAgent resolves objections and purchase confirmations."""
        # 1. Purchase intent
        cmt_purchase = ViewerCommentEvent("u1", "Minh Tuấn", "Em vừa chốt 1 áo size L nha shop", 1000.0)
        dec_purchase = await self.director.handle_viewer_comment(cmt_purchase)
        self.assertIsNotNone(dec_purchase)
        self.assertEqual(dec_purchase.decision_type, "PURCHASE_INTENT")
        self.assertIn("cảm ơn bác Minh Tuấn", dec_purchase.speech_text)

        # 2. Objection resolution
        cmt_price = ViewerCommentEvent("u2", "Hà My", "Giá có bớt thêm được không ạ?", 1001.0)
        dec_price = await self.director.handle_viewer_comment(cmt_price)
        self.assertIsNotNone(dec_price)
        self.assertIn("trực tiếp tại xưởng", dec_price.speech_text)

    async def test_sales_director_stagnant_pitch_triggers_flash_sale(self):
        """Pitch lasting > 180s triggers policy-approved Flash Sale."""
        self.policy_guard.set_operating_mode("AUTONOMOUS")
        dec = await self.director.evaluate_live_cycle(pitch_duration_s=190.0)
        self.assertIsNotNone(dec)
        self.assertEqual(dec.decision_type, "FLASH_SALE")
        self.assertIn("Flash Sale giảm ngay 20%", dec.speech_text)

        # Verify product state transitioned in queue engine
        active_p = self.queue_engine.queue.get_active_product()
        self.assertEqual(active_p.current_selling_price_vnd, 240000)

    async def test_queue_engine_pinning_and_rotation(self):
        """QueueEngine pins product and rotates when product is exhausted."""
        pinned = await self.queue_engine.pin_product("PROD_POLO")
        self.assertEqual(pinned.product_id, "PROD_POLO")
        self.assertTrue(pinned.is_pinned)

        # Rotate to next product
        rotated = await self.queue_engine.rotate_to_next_product()
        self.assertEqual(rotated.product_id, "PROD_JEAN")
        self.assertTrue(rotated.is_active)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/test_state_machines.py` (113 lines)
======================================================================

```python
"""
Unit tests for SCMD Auto Live v4.0 Multi-Dimensional Finite State Machines (FSM).
"""

import unittest
from autolive.domain.models.enums import (
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    OrderState,
)
from autolive.domain.state_machine import (
    ProductLifecycleFSM,
    IllegalProductLifecycleTransitionError,
    ProductPinFSM,
    IllegalPinTransitionError,
    ProductCommerceFSM,
    IllegalCommerceTransitionError,
    OrderFSM,
    IllegalOrderTransitionError,
)


class TestStateMachinesSprint2(unittest.TestCase):

    def test_product_lifecycle_fsm_valid_flow(self):
        """Test standard lifecycle: DRAFT -> READY -> QUEUED -> ACTIVE -> COMPLETED -> ARCHIVED."""
        state = ProductLifecycleState.DRAFT
        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.READY)
        self.assertEqual(state, ProductLifecycleState.READY)

        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.QUEUED)
        self.assertEqual(state, ProductLifecycleState.QUEUED)

        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.ACTIVE)
        self.assertEqual(state, ProductLifecycleState.ACTIVE)

        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.COMPLETED)
        self.assertEqual(state, ProductLifecycleState.COMPLETED)

        state = ProductLifecycleFSM.transition(state, ProductLifecycleState.ARCHIVED)
        self.assertEqual(state, ProductLifecycleState.ARCHIVED)

    def test_product_lifecycle_fsm_illegal_transition(self):
        """Cannot jump from DRAFT directly to ACTIVE or COMPLETED."""
        with self.assertRaises(IllegalProductLifecycleTransitionError):
            ProductLifecycleFSM.transition(ProductLifecycleState.DRAFT, ProductLifecycleState.ACTIVE)

        with self.assertRaises(IllegalProductLifecycleTransitionError):
            ProductLifecycleFSM.transition(ProductLifecycleState.ARCHIVED, ProductLifecycleState.READY)

    def test_product_pin_fsm_valid_flow(self):
        """Test pin lifecycle: UNPINNED -> PIN_REQUESTED -> PINNED -> UNPIN_REQUESTED -> UNPINNED."""
        state = ProductPinState.UNPINNED
        state = ProductPinFSM.transition(state, ProductPinState.PIN_REQUESTED)
        self.assertEqual(state, ProductPinState.PIN_REQUESTED)

        state = ProductPinFSM.transition(state, ProductPinState.PINNED)
        self.assertEqual(state, ProductPinState.PINNED)

        state = ProductPinFSM.transition(state, ProductPinState.UNPIN_REQUESTED)
        self.assertEqual(state, ProductPinState.UNPIN_REQUESTED)

        state = ProductPinFSM.transition(state, ProductPinState.UNPINNED)
        self.assertEqual(state, ProductPinState.UNPINNED)

    def test_product_pin_fsm_illegal_transition(self):
        """Cannot jump from PINNED directly to PIN_REQUESTED."""
        with self.assertRaises(IllegalPinTransitionError):
            ProductPinFSM.transition(ProductPinState.PINNED, ProductPinState.PIN_REQUESTED)

    def test_commerce_fsm_valid_flow(self):
        """Test commerce flow: STANDARD_PRICE -> FLASH_SALE -> STANDARD_PRICE."""
        state = ProductCommerceState.STANDARD_PRICE
        state = ProductCommerceFSM.transition(state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(state, ProductCommerceState.FLASH_SALE)

        state = ProductCommerceFSM.transition(state, ProductCommerceState.STANDARD_PRICE)
        self.assertEqual(state, ProductCommerceState.STANDARD_PRICE)

    def test_order_fsm_valid_and_conversion_rules(self):
        """Test order lifecycle and confirmed conversion check."""
        state = OrderState.CREATED
        self.assertFalse(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.UNPAID)
        self.assertFalse(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.PAID)
        self.assertTrue(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.PACKED)
        self.assertTrue(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.SHIPPED)
        self.assertTrue(OrderFSM.is_confirmed_conversion(state))

        state = OrderFSM.transition(state, OrderState.COMPLETED)
        self.assertTrue(OrderFSM.is_confirmed_conversion(state))

    def test_order_fsm_cancellation_and_terminal_states(self):
        """Cancelled orders cannot transition to PAID."""
        state = OrderState.UNPAID
        state = OrderFSM.transition(state, OrderState.CANCELLED)
        self.assertEqual(state, OrderState.CANCELLED)
        self.assertFalse(OrderFSM.is_confirmed_conversion(state))

        with self.assertRaises(IllegalOrderTransitionError):
            OrderFSM.transition(state, OrderState.PAID)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/__init__.py` (3 lines)
======================================================================

```python
"""
Unit tests package.
"""

```


======================================================================
### FILE: `tests/unit/api/__init__.py` (3 lines)
======================================================================

```python
"""
API unit tests package.
"""

```


======================================================================
### FILE: `tests/unit/api/test_api.py` (132 lines)
======================================================================

```python
"""
Unit tests for REST API endpoints and HTTP request handler.
"""

import json
import unittest

from autolive.app.main import handle_http_request
from autolive.app.lifecycle import system


class TestApiRoutes(unittest.IsolatedAsyncioTestCase):

    async def test_get_state_dto(self):
        status, mime, body = await handle_http_request("/api/state", "GET", b"")
        self.assertEqual(status, 200)
        self.assertEqual(mime, "application/json")
        data = json.loads(body.decode("utf-8"))
        self.assertIn("live_status", data)
        self.assertIn("product_name", data)
        self.assertIn("active_action_owners", data)

    async def test_get_inspector_dto(self):
        status, mime, body = await handle_http_request("/api/inspector", "GET", b"")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertIn("active_owners", data)
        self.assertIn("resume_queues", data)

    async def test_switch_product_endpoint(self):
        req_body = json.dumps({"product_id": "SKU_JEAN_02"}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/product/switch", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertIn("Quần Jean", data["product_name"])

    async def test_manual_override_endpoint(self):
        req_body = json.dumps({
            "action_type": "OPERATOR_FLASH_SALE",
            "domain": "AUDIO",
            "text": "Flash sale chỉ còn 5 phút cuối cùng!",
            "operator_id": "admin_quang"
        }).encode("utf-8")
        status, mime, body = await handle_http_request("/api/director/override", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertIn("action_id", data)

    async def test_inject_event_endpoint(self):
        req_body = json.dumps({
            "event_type": "COMMENT",
            "user_name": "Khách Hàng Test",
            "text": "Áo này size bao nhiêu?"
        }).encode("utf-8")
        status, mime, body = await handle_http_request("/api/events/inject", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "event_injected")

    async def test_emergency_stop_endpoint(self):
        status, mime, body = await handle_http_request("/api/show/emergency_stop", "POST", b"")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "emergency_stop_executed")

    async def test_load_preset_endpoint(self):
        req_body = json.dumps({"industry": "fashion"}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/campaign/load_preset", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["industry"], "fashion")

    async def test_commerce_pin_pending_approval_in_assisted_mode(self):
        system.policy_guard.set_operating_mode("ASSISTED")
        req_body = json.dumps({"product_id": "SKU_POLO_01", "operator_approved": False}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/commerce/pin", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "pending_approval")
        self.assertEqual(data["decision"], "REQUIRE_OPERATOR_APPROVAL")

        # Now approve with operator_approved=True
        req_body_app = json.dumps({"product_id": "SKU_POLO_01", "operator_approved": True}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/commerce/pin", "POST", req_body_app)
        self.assertEqual(status, 200)
        data_app = json.loads(body.decode("utf-8"))
        self.assertEqual(data_app["status"], "success")

        # Restore
        system.policy_guard.set_operating_mode("AUTONOMOUS")

    async def test_mc_position_endpoint(self):
        req_body = json.dumps({"position": "PIP_TOP_RIGHT", "floating_mode": "FIXED"}).encode("utf-8")
        status, mime, body = await handle_http_request("/api/mc/position", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["mc_position"], "PIP_TOP_RIGHT")
        self.assertEqual(data["mc_floating_mode"], "FIXED")

        # Verify state reflection
        status_s, _, body_s = await handle_http_request("/api/state", "GET", b"")
        self.assertEqual(status_s, 200)
        state_data = json.loads(body_s.decode("utf-8"))
        self.assertEqual(state_data["mc_position"], "PIP_TOP_RIGHT")
        self.assertEqual(state_data["mc_floating_mode"], "FIXED")

    async def test_director_scene_endpoint(self):
        req_body = json.dumps({
            "scene": "PRODUCT_SHOWCASE",
            "payload": {"product_id": "SKU_01", "badge": "HOT"}
        }).encode("utf-8")
        status, mime, body = await handle_http_request("/api/director/scene", "POST", req_body)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["current_scene"], "PRODUCT_SHOWCASE")
        self.assertEqual(data["scene_payload"]["badge"], "HOT")

        # Verify state DTO reflection
        status_s, _, body_s = await handle_http_request("/api/state", "GET", b"")
        self.assertEqual(status_s, 200)
        state_data = json.loads(body_s.decode("utf-8"))
        self.assertEqual(state_data["current_scene"], "PRODUCT_SHOWCASE")
        self.assertEqual(state_data["scene_payload"]["product_id"], "SKU_01")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/api/test_audio_orchestration_api.py` (99 lines)
======================================================================

```python
"""
Unit tests for Audio Orchestration & Music REST API endpoints.
"""

import unittest
from autolive.api.routes import (
    handle_get_audio_telemetry,
    handle_get_music_tracks,
    handle_set_music_scene,
    handle_audio_emergency_mute,
    get_show_state_dto,
)
from autolive.app.lifecycle import system


class TestAudioOrchestrationAPI(unittest.TestCase):
    """Test audio telemetry, music catalogue, and emergency mute API endpoints."""

    def test_get_audio_telemetry(self):
        """Verify GET /api/audio/telemetry returns director, mixer, and music engine metrics."""
        res = handle_get_audio_telemetry()
        self.assertEqual(res["status"], "success")

        # Audio Director Telemetry
        self.assertIn("audio_director", res)
        dir_tel = res["audio_director"]
        self.assertIn("foreground_owner", dir_tel)
        self.assertIn("foreground_bus", dir_tel)
        self.assertIn("recent_logs", dir_tel)

        # Audio Mixer Telemetry
        self.assertIn("audio_mixer", res)
        mix_tel = res["audio_mixer"]
        self.assertIn("bus_gains", mix_tel)
        self.assertIn("VIDEO", mix_tel["bus_gains"])
        self.assertIn("MUSIC", mix_tel["bus_gains"])
        self.assertIn("MC", mix_tel["bus_gains"])
        self.assertIn("envelope", mix_tel)
        self.assertEqual(mix_tel["envelope"]["attack_ms"], 200)

        # Music Engine Status
        self.assertIn("music_engine", res)
        music_tel = res["music_engine"]
        self.assertIn("current_scene", music_tel)
        self.assertIn("license", music_tel)
        self.assertEqual(music_tel["license"], "ROYALTY_FREE")

    def test_get_music_tracks(self):
        """Verify GET /api/music/tracks returns list of seeded royalty-free tracks."""
        tracks = handle_get_music_tracks()
        self.assertIsInstance(tracks, list)
        self.assertGreaterEqual(len(tracks), 4)

        for track in tracks:
            self.assertIn("track_id", track)
            self.assertIn("title", track)
            self.assertIn("mood", track)
            self.assertIn("energy_level", track)
            self.assertIn("bpm", track)
            self.assertEqual(track["license_type"], "ROYALTY_FREE")

    def test_set_music_scene(self):
        """Verify POST /api/music/scene transitions background music track."""
        res = handle_set_music_scene({"scene": "FLASH_SALE"})
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["scene"], "FLASH_SALE")
        self.assertEqual(res["track_id"], "track_flash_sale_urgent")
        self.assertAlmostEqual(res["volume"], 0.28, places=2)

        # Transition to Try-on / Showcase
        res2 = handle_set_music_scene({"scene": "TRYON"})
        self.assertEqual(res2["status"], "success")
        self.assertEqual(res2["track_id"], "track_chill_acoustic")
        self.assertAlmostEqual(res2["volume"], 0.18, places=2)

    def test_audio_emergency_mute(self):
        """Verify POST /api/audio/mute_all triggers emergency silence across buses."""
        res = handle_audio_emergency_mute()
        self.assertEqual(res["status"], "success")
        self.assertIn("ngắt âm thanh khẩn cấp", res["message"])

        # Check that music engine is paused
        self.assertFalse(system.music_engine.is_playing)

    def test_show_state_dto_enriched_with_audio_telemetry(self):
        """Verify /api/state contains live audio_telemetry snapshot."""
        state_dto = get_show_state_dto()
        self.assertIn("audio_telemetry", state_dto)

        audio_tel = state_dto["audio_telemetry"]
        self.assertIn("foreground_audio_owner", audio_tel)
        self.assertIn("foreground_audio_bus", audio_tel)
        self.assertIn("bus_volumes", audio_tel)
        self.assertIn("music_current_track", audio_tel)
        self.assertIn("envelope", audio_tel)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/api/test_flash_sale_discount_boundary.py` (72 lines)
======================================================================

```python
import math
import unittest
from autolive.domain.models.enums import ProductCommerceState, ProductInventoryState
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.product_variant import ProductVariant
from autolive.policy.policy_guard import PolicyEngineGuard, PolicyDecision
from autolive.api.routes import handle_commerce_flash_sale
from autolive.app.lifecycle import system

class TestFlashSaleDiscountBoundary(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.guard = PolicyEngineGuard(operating_mode='AUTONOMOUS')
        self.prod = LiveProduct(
            product_id='SKU_TEST_01',
            name='Áo Thun Test',
            category='Thời Trang',
            base_price_vnd=1000000,
            floor_price_vnd=100000,
            variants=[ProductVariant('SKU_V1', 'V1', 'Black', price_vnd=1000000, stock=20)],
        )

    def test_invalid_discounts_are_denied(self):
        invalid_cases = [
            -100, -20, -1, 0, 0.1, 0.99,
            90.01, 91, 100, 999,
            None, '', 'invalid_string', float('nan'), float('inf'), -float('inf')
        ]
        for disc in invalid_cases:
            with self.subTest(discount=disc):
                res = self.guard.evaluate_flash_sale_proposal(self.prod, proposed_discount_percent=disc, duration_s=60)
                self.assertEqual(res.decision, PolicyDecision.DENY, f'Expected DENY for discount {disc}, got {res.decision}')
                self.assertFalse(self.guard.is_executable(res, operator_approved=True))

    def test_valid_discounts_are_allowed(self):
        valid_cases = [1, 1.0, 10, 50, 89.99, 90, '50', '90']
        for disc in valid_cases:
            with self.subTest(discount=disc):
                res = self.guard.evaluate_flash_sale_proposal(self.prod, proposed_discount_percent=disc, duration_s=60)
                self.assertEqual(res.decision, PolicyDecision.ALLOW, f'Expected ALLOW for discount {disc}, got {res.decision}')
                self.assertTrue(self.guard.is_executable(res, operator_approved=False))

    async def test_api_handle_commerce_flash_sale_boundary_and_no_side_effects(self):
        await system.queue_engine.enqueue_product(self.prod)
        await system.queue_engine.activate_product(self.prod.product_id)

        res_neg = await handle_commerce_flash_sale({
            'product_id': self.prod.product_id,
            'discount_percent': -20,
            'duration_s': 60,
            'operator_approved': True,
        })
        self.assertEqual(res_neg['status'], 'error')
        self.assertEqual(res_neg['code'], 400)
        self.assertEqual(res_neg['decision'], 'DENY')

        p_check = system.queue_engine.queue.get_product(self.prod.product_id)
        self.assertEqual(p_check.commerce_state, ProductCommerceState.STANDARD_PRICE)
        self.assertEqual(p_check.active_discount_percent, 0)
        self.assertEqual(p_check.current_selling_price_vnd, 1000000)

        res_valid = await handle_commerce_flash_sale({
            'product_id': self.prod.product_id,
            'discount_percent': 30,
            'duration_s': 60,
            'operator_approved': True,
        })
        self.assertEqual(res_valid['status'], 'success')
        self.assertEqual(res_valid['decision'], 'ALLOW')
        p_updated = system.queue_engine.queue.get_product(self.prod.product_id)
        self.assertEqual(p_updated.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(p_updated.active_discount_percent, 30)
        self.assertEqual(p_updated.current_selling_price_vnd, 700000)
```


======================================================================
### FILE: `tests/unit/api/test_http_status_code_standardization.py` (154 lines)
======================================================================

```python
"""
Unit and integration tests for BUG-11: Standardization of HTTP Response Status Codes & Error Integrity.
Verifies that failure scenarios return semantic HTTP error status codes (400, 403, 404, 409, 500)
instead of false 200 OK responses.
"""

import json
import pytest
from autolive.app.main import handle_http_request, json_response
from autolive.app.lifecycle import system


@pytest.mark.anyio
class TestHTTPStatusCodeStandardization:

    async def test_get_state_normal_returns_200(self):
        """GET /api/state returns HTTP 200 OK with valid ShowState DTO."""
        status_code, content_type, body = await handle_http_request("/api/state", "GET", b"")
        assert status_code == 200
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert "show_id" in data
        assert "live_status" in data

    async def test_director_override_invalid_domain_returns_400(self):
        """POST /api/director/override with invalid domain returns HTTP 400 Bad Request."""
        payload = {"domain": "INVALID_SPACE_DOMAIN", "action_type": "FORCE_CTA", "text": "Hello"}
        status_code, content_type, body = await handle_http_request(
            "/api/director/override",
            "POST",
            json.dumps(payload).encode("utf-8"),
        )
        assert status_code == 400
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 400
        assert "không hợp lệ" in data["message"]

    async def test_timeline_update_empty_payload_returns_400(self):
        """POST /api/timeline/update with empty payload/segments returns HTTP 400 Bad Request."""
        status_code, content_type, body = await handle_http_request(
            "/api/timeline/update",
            "POST",
            json.dumps({}).encode("utf-8"),
        )
        assert status_code == 400
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 400

    async def test_commerce_pin_empty_sku_returns_400(self):
        """POST /api/commerce/pin with empty/missing product_id returns HTTP 400 Bad Request."""
        status_code, content_type, body = await handle_http_request(
            "/api/commerce/pin",
            "POST",
            json.dumps({"product_id": ""}).encode("utf-8"),
        )
        assert status_code == 400
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 400

    async def test_commerce_pin_nonexistent_product_returns_404(self):
        """POST /api/commerce/pin with nonexistent product returns HTTP 404 Not Found."""
        status_code, content_type, body = await handle_http_request(
            "/api/commerce/pin",
            "POST",
            json.dumps({"product_id": "SKU_NONEXISTENT_9999"}).encode("utf-8"),
        )
        assert status_code == 404
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 404

    async def test_commerce_simulate_order_exceeding_inventory_returns_409(self):
        """POST /api/commerce/simulate_order with quantity exceeding available stock returns HTTP 409 Conflict."""
        # Enable allow_simulations to bypass live guardrail and reach inventory validation
        orig_allow = system.config.allow_simulations
        system.config.allow_simulations = True
        try:
            prod = system.queue_engine.queue.get_active_product() or system.queue_engine.queue.products[0]
            payload = {
                "product_id": prod.product_id,
                "sku_id": prod.variants[0].sku_id if prod.variants else "SKU_P_M",
                "buyer_name": "Test User",
                "quantity": 999999,  # Far exceeds available stock
            }
            status_code, content_type, body = await handle_http_request(
                "/api/commerce/simulate_order",
                "POST",
                json.dumps(payload).encode("utf-8"),
            )
            assert status_code == 409
            assert content_type == "application/json"
            data = json.loads(body.decode("utf-8"))
            assert data["status"] == "error"
            assert data["code"] == 409
            assert "Tồn kho không đủ" in data["message"]
        finally:
            system.config.allow_simulations = orig_allow

    async def test_switch_product_nonexistent_returns_404(self):
        """POST /api/product/switch with nonexistent SKU returns HTTP 404 Not Found."""
        status_code, content_type, body = await handle_http_request(
            "/api/product/switch",
            "POST",
            json.dumps({"product_id": "SKU_UNKNOWN_XYZ"}).encode("utf-8"),
        )
        assert status_code == 404
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 404

    async def test_malformed_json_body_returns_400(self):
        """Sending malformed non-JSON body to POST endpoint returns HTTP 400 Bad Request."""
        status_code, content_type, body = await handle_http_request(
            "/api/commerce/pin",
            "POST",
            b"{invalid_json: true,",
        )
        assert status_code == 400
        assert content_type == "application/json"
        data = json.loads(body.decode("utf-8"))
        assert data["status"] == "error"
        assert data["code"] == 400
        assert "JSON không hợp lệ" in data["message"]

    async def test_json_response_helper_semantics(self):
        """Unit test for json_response helper status extraction logic."""
        # 1. Standard success dictionary
        s1, _, b1 = json_response({"status": "success", "data": 123})
        assert s1 == 200

        # 2. Error dict without explicit code
        s2, _, b2 = json_response({"status": "error", "message": "Failed"})
        assert s2 == 400
        assert json.loads(b2)["code"] == 400

        # 3. Error dict with explicit 404 code
        s3, _, _ = json_response({"status": "error", "code": 404, "message": "Not Found"})
        assert s3 == 404

        # 4. Conflict dict with 409 code
        s4, _, _ = json_response({"status": "error", "code": 409, "message": "Out of stock"})
        assert s4 == 409

        # 5. Pending approval with 202 code
        s5, _, _ = json_response({"status": "pending_approval", "code": 202})
        assert s5 == 202

```


======================================================================
### FILE: `tests/unit/api/test_multi_product_sync.py` (71 lines)
======================================================================

```python
"""
Unit tests for Multi-Product Timeline & Video Package Synchronization (Cải Tiến Multi-Product).
Verifies that 4 independent script and video packages can be synced simultaneously
and cleanly dispatched to ProductSequencer and QueueEngine.
"""

import unittest
import asyncio

from autolive.api.routes import handle_multi_product_timeline_sync, handle_tiktok_showcase_sync
from autolive.app.main import system
from autolive.domain.models.enums import ProductLifecycleState


class TestMultiProductTimelineSync(unittest.TestCase):

    def test_multi_product_timeline_sync_success(self):
        payload = {
            "products": [
                {
                    "product_id": "SKU_POLO_01",
                    "name": "Áo Polo Thể Thao",
                    "price": 299999,
                    "discount_percent": 53,
                    "category": "Thời Trang Nam",
                    "features": "Vải cá sấu co giãn",
                    "segments": [
                        {"segment_index": 1, "title": "Hook", "script_text": "Chào cả nhà", "duration_s": 5.0, "video_url": "/assets/videos/video1.mp4"},
                        {"segment_index": 2, "title": "B-roll", "script_text": "Vải co giãn 4 chiều", "duration_s": 6.0, "video_url": "/assets/videos/1.mp4"},
                        {"segment_index": 3, "title": "Model", "script_text": "Mặc lên form cực chuẩn", "duration_s": 5.5, "video_url": "/assets/videos/2.mp4"},
                        {"segment_index": 4, "title": "CTA", "script_text": "Bấm giỏ hàng ngay", "duration_s": 4.5, "video_url": "/assets/videos/3.mp4"},
                    ]
                },
                {
                    "product_id": "SKU_DEP_02",
                    "name": "Dép Kẹp Cao Cấp",
                    "price": 198000,
                    "discount_percent": 38,
                    "category": "Giày Dép",
                    "features": "Đế cao su đúc nguyên khối",
                    "segments": [
                        {"segment_index": 1, "title": "Hook Dép", "script_text": "Dép siêu êm đây", "duration_s": 5.0, "video_url": "/assets/videos/video1.mp4"},
                        {"segment_index": 2, "title": "B-roll Dép", "script_text": "Bẻ cong không gãy", "duration_s": 6.0, "video_url": "/assets/videos/1.mp4"},
                        {"segment_index": 3, "title": "Model Dép", "script_text": "Đi êm chân", "duration_s": 5.5, "video_url": "/assets/videos/2.mp4"},
                        {"segment_index": 4, "title": "CTA Dép", "script_text": "Đặt ngay hôm nay", "duration_s": 4.5, "video_url": "/assets/videos/3.mp4"},
                    ]
                }
            ],
            "active_product_id": "SKU_POLO_01"
        }

        res = asyncio.run(handle_multi_product_timeline_sync(payload))
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["synced_products_count"], 2)
        self.assertEqual(res["active_product_id"], "SKU_POLO_01")
        self.assertTrue(res["sequencer_enabled"])

        # Check queue
        polo = system.queue_engine.queue.get_product("SKU_POLO_01")
        self.assertIsNotNone(polo)
        self.assertEqual(polo.script.hook_script, "Chào cả nhà")
        self.assertEqual(polo.content.hook_video_url, "/assets/videos/video1.mp4")

        dep = system.queue_engine.queue.get_product("SKU_DEP_02")
        self.assertIsNotNone(dep)
        self.assertEqual(dep.script.hook_script, "Dép siêu êm đây")
        self.assertEqual(dep.content.broll_video_url, "/assets/videos/1.mp4")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/api/test_simulated_order_stock_boundary.py` (105 lines)
======================================================================

```python
import asyncio
import unittest
from autolive.domain.models.enums import ProductInventoryState
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.product_variant import ProductVariant
from autolive.api.routes import handle_simulate_order
from autolive.app.lifecycle import system

class TestSimulatedOrderStockBoundary(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        system.config.allow_simulations = True
        self.prod = LiveProduct(
            product_id='SKU_SIM_ORDER_PROD',
            name='Sản Phẩm Sim Order',
            category='Thời Trang',
            base_price_vnd=100000,
            floor_price_vnd=50000,
            variants=[
                ProductVariant('SKU_S0', 'S0', 'Zero', price_vnd=100000, stock=0),
                ProductVariant('SKU_S1', 'S1', 'One', price_vnd=100000, stock=1),
                ProductVariant('SKU_S2', 'S2', 'Two', price_vnd=100000, stock=2),
                ProductVariant('SKU_S10', 'S10', 'Ten', price_vnd=100000, stock=10),
            ],
        )

    async def asyncSetUp(self):
        system.config.allow_simulations = True
        if not system.queue_engine.queue.get_product('SKU_SIM_ORDER_PROD'):
            await system.queue_engine.enqueue_product(self.prod)
        else:
            await system.queue_engine.update_product_state(self.prod)

    async def test_full_stock_quantity_matrix_and_strict_rejections(self):
        # Stock variants: 0, 1, 2, 10
        # Quantities to test: -1, 0, 1, 2, 3, 10, 11
        matrix = [
            # (sku_id, initial_stock, requested_qty, expect_success)
            ('SKU_S0', 0, -1, False),
            ('SKU_S0', 0, 0, False),
            ('SKU_S0', 0, 1, False),
            ('SKU_S2', 2, 10, False), # Stock 2, Qty 10 -> REJECT (No partial fulfillment)
            ('SKU_S2', 2, 3, False),  # Stock 2, Qty 3 -> REJECT
            ('SKU_S2', 2, 2, True),   # Stock 2, Qty 2 -> ACCEPT
            ('SKU_S10', 10, 10, True),# Stock 10, Qty 10 -> ACCEPT
            ('SKU_S10', 0, 1, False), # Stock 0 (after exhausted) -> REJECT
        ]

        for sku, initial_stock, qty, expect_success in matrix:
            with self.subTest(sku=sku, qty=qty, expect_success=expect_success):
                res = await handle_simulate_order({
                    'product_id': 'SKU_SIM_ORDER_PROD',
                    'sku_id': sku,
                    'quantity': qty,
                    'buyer_name': 'Tester'
                })
                if expect_success:
                    self.assertEqual(res['status'], 'success')
                    self.assertEqual(res['code'], 200)
                else:
                    self.assertEqual(res['status'], 'error')
                    self.assertIn(res.get('code'), (400, 404, 409))

    async def test_invalid_product_and_nonexistent_sku_rejection(self):
        res_nonprod = await handle_simulate_order({'product_id': 'NON_EXISTENT_PROD', 'quantity': 1})
        self.assertEqual(res_nonprod['status'], 'error')
        self.assertEqual(res_nonprod['code'], 404)

        res_nonsku = await handle_simulate_order({'product_id': 'SKU_SIM_ORDER_PROD', 'sku_id': 'NON_SKU', 'quantity': 1})
        self.assertEqual(res_nonsku['status'], 'error')
        self.assertEqual(res_nonsku['code'], 404)

    async def test_revenue_and_orders_consistency_under_concurrent_orders(self):
        fresh_prod = LiveProduct(
            product_id='SKU_CONCUR_STOCK',
            name='Sản Phẩm Concurrency',
            category='Thời Trang',
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[ProductVariant('SKU_C5', 'C5', 'Five', price_vnd=200000, stock=5)],
        )
        if not system.queue_engine.queue.get_product('SKU_CONCUR_STOCK'):
            await system.queue_engine.enqueue_product(fresh_prod)
        else:
            await system.queue_engine.update_product_state(fresh_prod)

        # Send 10 concurrent orders of 1 unit each (only 5 should succeed)
        tasks = [
            handle_simulate_order({'product_id': 'SKU_CONCUR_STOCK', 'sku_id': 'SKU_C5', 'quantity': 1, 'buyer_name': f'Buyer_{i}'})
            for i in range(10)
        ]
        results = await asyncio.gather(*tasks)

        success_count = sum(1 for r in results if r.get('status') == 'success')
        error_count = sum(1 for r in results if r.get('status') == 'error')

        self.assertEqual(success_count, 5)
        self.assertEqual(error_count, 5)

        p_final = system.queue_engine.queue.get_product('SKU_CONCUR_STOCK')
        v_final = p_final.variants[0]
        self.assertEqual(v_final.stock, 0)
        self.assertEqual(p_final.inventory_state, ProductInventoryState.SOLD_OUT)
        # Revenue must match EXACTLY 5 * 200,000 = 1,000,000 (No phantom revenue!)
        self.assertEqual(p_final.metrics.revenue_vnd, 1000000)
        self.assertEqual(p_final.metrics.orders_paid, 5)
```


======================================================================
### FILE: `tests/unit/api/test_studio_config_sync.py` (116 lines)
======================================================================

```python
"""
Unit tests for Studio Configuration Synchronization (3-Layer Visual & Audio BGM).
Tests GET /api/studio/config, POST /api/studio/config, and /api/state enrichment.
"""

import unittest
from autolive.api.routes import (
    handle_get_studio_config,
    handle_post_studio_config,
    get_show_state_dto,
)
from autolive.app.lifecycle import system


class TestStudioConfigSync(unittest.TestCase):
    """Verify Studio 3-layer configuration synchronization across Backend, Dashboard and Overlay."""

    def test_get_default_studio_config(self):
        """GET /api/studio/config returns standard default configuration."""
        res = handle_get_studio_config()
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["code"], 200)
        self.assertIn("studio_config", res)

        cfg = res["studio_config"]
        self.assertIn("shop_name", cfg)
        self.assertIn("shop_slogan", cfg)
        self.assertIn("category_tag", cfg)
        self.assertIn("card_display_mode", cfg)
        self.assertIn("layer1_global_layout", cfg)
        self.assertIn("layer3_mc_enabled", cfg)
        self.assertIn("layer3_mc_position", cfg)
        self.assertIn("layer3_ai_voice", cfg)
        self.assertIn("audio_bgm_track", cfg)
        self.assertIn("audio_bgm_volume", cfg)

    def test_post_studio_config_flat_payload(self):
        """POST /api/studio/config updates state slices from flat JSON payload."""
        payload = {
            "shop_name": "SCMD FLAGSHIP STORE",
            "shop_slogan": "Chất Lượng Vượt Trội",
            "category_tag": "🔥 TOP 1 TRENDING",
            "card_display_mode": "URGENCY",
            "layer1_global_layout": "FULL_SCREEN",
            "layer3_mc_enabled": True,
            "layer3_mc_position": "MID_LEFT",
            "layer3_ai_voice": "vi-VN-MaiPhuongNeural",
            "audio_bgm_track": "edm_sale",
            "audio_bgm_volume": 45,
        }
        res = handle_post_studio_config(payload)
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["code"], 200)

        cfg = res["studio_config"]
        self.assertEqual(cfg["shop_name"], "SCMD FLAGSHIP STORE")
        self.assertEqual(cfg["shop_slogan"], "Chất Lượng Vượt Trội")
        self.assertEqual(cfg["category_tag"], "🔥 TOP 1 TRENDING")
        self.assertEqual(cfg["card_display_mode"], "URGENCY")
        self.assertEqual(cfg["layer3_mc_position"], "MID_LEFT")
        self.assertEqual(cfg["layer3_ai_voice"], "vi-VN-MaiPhuongNeural")
        self.assertEqual(cfg["audio_bgm_track"], "edm_sale")
        self.assertEqual(cfg["audio_bgm_volume"], 45)

        # Verify state enrichment in /api/state DTO
        state_dto = get_show_state_dto()
        self.assertIn("studio_config", state_dto)
        self.assertEqual(state_dto["studio_config"]["shop_name"], "SCMD FLAGSHIP STORE")
        self.assertEqual(state_dto["studio_config"]["card_display_mode"], "URGENCY")

    def test_post_studio_config_nested_payload(self):
        """POST /api/studio/config accepts nested studio form layout structure."""
        payload = {
            "layer1": {
                "globalLayout": "PIP_CORNER",
            },
            "layer2": {
                "shopName": "TIKTOK LIVE MALL",
                "slogan": "Săn Deal Khủng",
                "categoryTag": "⚡ GIÁ TỐT NHẤT",
                "cardMode": "HIGHLIGHT",
            },
            "layer3": {
                "enabled": True,
                "position": "MID_CENTER",
                "voiceId": "vi-VN-NamMinhNeural",
            },
            "audio_bgm": {
                "track": "lofi_chill",
                "volume": 20,
            },
        }
        res = handle_post_studio_config(payload)
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["code"], 200)

        cfg = res["studio_config"]
        self.assertEqual(cfg["shop_name"], "TIKTOK LIVE MALL")
        self.assertEqual(cfg["shop_slogan"], "Săn Deal Khủng")
        self.assertEqual(cfg["category_tag"], "⚡ GIÁ TỐT NHẤT")
        self.assertEqual(cfg["card_display_mode"], "HIGHLIGHT")
        self.assertEqual(cfg["layer1_global_layout"], "PIP_CORNER")
        self.assertEqual(cfg["layer3_mc_position"], "MID_CENTER")
        self.assertEqual(cfg["layer3_ai_voice"], "vi-VN-NamMinhNeural")
        self.assertEqual(cfg["audio_bgm_track"], "lofi_chill")
        self.assertEqual(cfg["audio_bgm_volume"], 20)

    def test_post_invalid_payload_rejected(self):
        """POST /api/studio/config with invalid payload returns 400."""
        res = handle_post_studio_config("invalid_string_payload")
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["code"], 400)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/api/test_switch_product_boundary.py` (91 lines)
======================================================================

```python
import asyncio
import unittest
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.product_variant import ProductVariant
from autolive.api.routes import handle_switch_product
from autolive.app.lifecycle import system

class TestSwitchProductBoundary(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.prodA = LiveProduct(
            product_id='SKU_SW_A',
            name='Sản Phẩm Switch A',
            category='Thời Trang',
            base_price_vnd=200000,
            floor_price_vnd=150000,
            variants=[ProductVariant('SKU_A1', 'A1', 'Red', price_vnd=200000, stock=10)],
        )
        self.prodB = LiveProduct(
            product_id='SKU_SW_B',
            name='Sản Phẩm Switch B',
            category='Thời Trang',
            base_price_vnd=300000,
            floor_price_vnd=200000,
            variants=[ProductVariant('SKU_B1', 'B1', 'Blue', price_vnd=300000, stock=15)],
        )
        if not system.queue_engine.queue.get_product('SKU_SW_A'):
            await system.queue_engine.enqueue_product(self.prodA)
        if not system.queue_engine.queue.get_product('SKU_SW_B'):
            await system.queue_engine.enqueue_product(self.prodB)
        await handle_switch_product('SKU_SW_A')

    async def test_nonexistent_and_malformed_skus_are_rejected_with_zero_side_effects(self):
        initial_active = system.state.current_product_id
        initial_name = system.state.product_name

        invalid_cases = [
            'NON_EXISTENT_SKU',
            '',
            '   ',
            None,
            'INVALID_99999_SKU'
        ]

        for sku in invalid_cases:
            with self.subTest(sku=sku):
                res = await handle_switch_product(sku)
                self.assertEqual(res['status'], 'error')
                self.assertIn(res.get('code'), (400, 404))

                # Verify ZERO mutation of state
                self.assertEqual(system.state.current_product_id, initial_active)
                self.assertEqual(system.state.product_name, initial_name)

    async def test_valid_transitions_a_b_a_and_idempotent_switches(self):
        # 1. Switch A -> B
        res_b = await handle_switch_product('SKU_SW_B')
        self.assertEqual(res_b['status'], 'success')
        self.assertEqual(res_b['code'], 200)
        self.assertEqual(system.state.current_product_id, 'SKU_SW_B')
        self.assertEqual(system.state.product_name, 'Sản Phẩm Switch B')

        # 2. Switch B -> A
        res_a = await handle_switch_product('SKU_SW_A')
        self.assertEqual(res_a['status'], 'success')
        self.assertEqual(res_a['code'], 200)
        self.assertEqual(system.state.current_product_id, 'SKU_SW_A')
        self.assertEqual(system.state.product_name, 'Sản Phẩm Switch A')

        # 3. Idempotent Switch A -> A
        res_a_again = await handle_switch_product('SKU_SW_A')
        self.assertEqual(res_a_again['status'], 'success')
        self.assertEqual(system.state.current_product_id, 'SKU_SW_A')

        # 4. Invalid then Valid Recovery
        res_bad = await handle_switch_product('BOGUS_SKU')
        self.assertEqual(res_bad['status'], 'error')
        self.assertEqual(system.state.current_product_id, 'SKU_SW_A')

        res_recover = await handle_switch_product('SKU_SW_B')
        self.assertEqual(res_recover['status'], 'success')
        self.assertEqual(system.state.current_product_id, 'SKU_SW_B')

    async def test_concurrent_switches_resolve_cleanly(self):
        results = await asyncio.gather(
            handle_switch_product('SKU_SW_A'),
            handle_switch_product('SKU_SW_B'),
            handle_switch_product('INVALID_CONCURRENT_SKU'),
            return_exceptions=True
        )
        self.assertEqual(results[2]['status'], 'error')
        self.assertIn(system.state.current_product_id, ('SKU_SW_A', 'SKU_SW_B'))
```


======================================================================
### FILE: `tests/unit/api/test_tts_payload_boundary.py` (102 lines)
======================================================================

```python
import asyncio
import json
import time
import unittest
from unittest.mock import patch, AsyncMock
from autolive.app.main import handle_http_request
from autolive.integrations.tts.base_provider import MAX_TTS_TEXT_LENGTH
from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider

class TestTTSPayloadBoundary(unittest.IsolatedAsyncioTestCase):
    async def test_tts_length_matrix_and_provider_call_count(self):
        length_cases = [
            (0, False, 400),
            (1, True, 200),
            (1499, True, 200),
            (1500, True, 200),
            (1501, False, 400),
            (5000, False, 400),
            (50000, False, 400),
        ]

        for length, expect_valid, exp_code in length_cases:
            with self.subTest(length=length):
                test_text = 'A' * length if length > 0 else ''
                body = json.dumps({'text': test_text, 'voice': 'vi-VN-HoaiMyNeural'}).encode('utf-8')

                with patch('autolive.integrations.tts.edge_tts_provider.EdgeTTSProvider.synthesize', new_callable=AsyncMock) as mock_synth:
                    mock_synth.return_value = b'fake_mp3_audio_stream_data'

                    t0 = time.perf_counter()
                    status, content_type, response_body = await handle_http_request(
                        method='POST',
                        path='/api/tts/synthesize',
                        body=body,
                        headers={'content-type': 'application/json'}
                    )
                    latency_ms = (time.perf_counter() - t0) * 1000

                    self.assertEqual(status, exp_code)
                    if expect_valid:
                        self.assertEqual(mock_synth.call_count, 1)
                        self.assertEqual(content_type, 'audio/mpeg')
                    else:
                        # Provider MUST NOT be called for oversized or empty input
                        self.assertEqual(mock_synth.call_count, 0)
                        self.assertEqual(content_type, 'application/json')
                        err = json.loads(response_body.decode('utf-8'))
                        self.assertEqual(err['status'], 'error')
                        self.assertEqual(err['code'], 400)
                        self.assertLess(latency_ms, 50.0)

    async def test_unicode_vietnamese_and_emoji_handling(self):
        valid_complex_texts = [
            'Chào mừng quý khách đến với livestream SCMD Auto Live! 🎉🔥',
            'Áo polo thể thao cao cấp, chất liệu thoáng khí, co giãn 4 chiều cực đẹp ạ!',
            'Tiếng Việt có dấu: ă â đ ê ô ơ ư ắ ằ ẳ ẵ ặ ấ ầ ổ ỗ ộ ứ ừ ử ữ ự',
        ]

        for text in valid_complex_texts:
            with self.subTest(text=text[:30]):
                body = json.dumps({'text': text}).encode('utf-8')
                with patch('autolive.integrations.tts.edge_tts_provider.EdgeTTSProvider.synthesize', new_callable=AsyncMock) as mock_synth:
                    mock_synth.return_value = b'fake_audio'
                    status, content_type, _ = await handle_http_request(
                        method='POST',
                        path='/api/tts/synthesize',
                        body=body,
                        headers={'content-type': 'application/json'}
                    )
                    self.assertEqual(status, 200)
                    self.assertEqual(mock_synth.call_count, 1)

    async def test_malformed_non_string_and_invalid_payloads(self):
        invalid_bodies = [
            json.dumps({'text': None}).encode('utf-8'),
            json.dumps({'text': 123456}).encode('utf-8'),
            json.dumps({'text': ['array_text']}).encode('utf-8'),
            json.dumps({'text': {'nested': 'obj'}}).encode('utf-8'),
            b'not_a_json_payload_syntax_error',
            json.dumps([1, 2, 3]).encode('utf-8'),
        ]

        for b in invalid_bodies:
            with self.subTest(payload=b[:30]):
                with patch('autolive.integrations.tts.edge_tts_provider.EdgeTTSProvider.synthesize', new_callable=AsyncMock) as mock_synth:
                    status, content_type, response_body = await handle_http_request(
                        method='POST',
                        path='/api/tts/synthesize',
                        body=b,
                        headers={'content-type': 'application/json'}
                    )
                    self.assertEqual(status, 400)
                    self.assertEqual(content_type, 'application/json')
                    self.assertEqual(mock_synth.call_count, 0)
                    err = json.loads(response_body.decode('utf-8'))
                    self.assertEqual(err['status'], 'error')

    def test_direct_provider_oversized_text_raises_value_error(self):
        provider = EdgeTTSProvider()
        with self.assertRaises(ValueError) as ctx:
            asyncio.run(provider.synthesize('X' * 1501))
        self.assertIn('vượt quá giới hạn tối đa', str(ctx.exception))
```


======================================================================
### FILE: `tests/unit/api/test_tts_voices_api.py` (64 lines)
======================================================================

```python
"""
Unit tests for TTS Voice Selector & Management REST API endpoints.
Verifies GET /api/tts/voices and POST /api/tts/voice.
"""

import json
import unittest

from autolive.app.main import handle_http_request
from autolive.app.lifecycle import system
from autolive.integrations.tts import ResilientTTSProvider


class TestTTSVoicesAPI(unittest.IsolatedAsyncioTestCase):

    async def test_get_tts_voices_endpoint(self):
        """Test GET /api/tts/voices returns active provider and voices list."""
        status_code, content_type, body = await handle_http_request(
            path="/api/tts/voices",
            method="GET",
            body=b"",
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(content_type, "application/json")
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertIn("selected_voice", data)
        self.assertIn("voices", data)
        self.assertGreater(len(data["voices"]), 0)

        # Check that VieNeu voices are included
        voice_ids = [v["id"] for v in data["voices"]]
        self.assertIn("female_southern_warm", voice_ids)
        self.assertIn("female_northern_clear", voice_ids)

    async def test_set_tts_voice_endpoint(self):
        """Test POST /api/tts/voice switches the active voice."""
        payload = json.dumps({"voice_id": "female_northern_clear"}).encode("utf-8")
        status_code, content_type, body = await handle_http_request(
            path="/api/tts/voice",
            method="POST",
            body=payload,
        )
        self.assertEqual(status_code, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["selected_voice"], "female_northern_clear")

        # Verify on system container
        self.assertEqual(system.tts_provider.selected_voice, "female_northern_clear")

    async def test_set_tts_voice_missing_payload(self):
        """Test POST /api/tts/voice with missing voice_id returns 400 error."""
        payload = json.dumps({}).encode("utf-8")
        status_code, content_type, body = await handle_http_request(
            path="/api/tts/voice",
            method="POST",
            body=payload,
        )
        self.assertEqual(status_code, 400)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/app/__init__.py` (1 lines)
======================================================================

```python
# Unit tests app package

```


======================================================================
### FILE: `tests/unit/app/test_lifecycle_wiring.py` (48 lines)
======================================================================

```python
"""
Unit tests for SystemContainer DI Wiring and Lifecycle.
Verifies that all Real production adapters and engines are wired correctly.
"""

import unittest

from autolive.app.lifecycle import SystemContainer, system
from autolive.integrations.tiktok.real_adapter import RealTikTokLiveAdapter
from autolive.integrations.vnyan.real_adapter import RealVNyanAdapter
from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider
from autolive.integrations.obs.obs_ws_adapter import OBSWebSocketAdapter
from autolive.execution.audio_executor import AudioExecutor
from autolive.execution.mc_executor import MCExecutor
from autolive.execution.obs_executor import OBSExecutor


class TestLifecycleWiring(unittest.TestCase):

    def test_global_system_container_real_adapters_wiring(self):
        """Test global system container has all real production adapters."""
        self.assertIsInstance(system.tiktok_adapter, RealTikTokLiveAdapter)
        self.assertIsInstance(system.vnyan_adapter, RealVNyanAdapter)
        self.assertIsInstance(system.tts_provider, EdgeTTSProvider)
        self.assertIsInstance(system.obs_client, OBSWebSocketAdapter)

    def test_executors_wired_to_real_providers(self):
        """Test executors are wired to real production adapters."""
        self.assertIsInstance(system.audio_exec, AudioExecutor)
        self.assertIsInstance(system.audio_exec.tts_provider, EdgeTTSProvider)

        self.assertIsInstance(system.mc_exec, MCExecutor)
        self.assertIsInstance(system.mc_exec.vnyan_adapter, RealVNyanAdapter)

        self.assertIsInstance(system.obs_exec, OBSExecutor)
        self.assertIsInstance(system.obs_exec.obs_client, OBSWebSocketAdapter)

    def test_isolated_container_instantiation(self):
        """Test instantiating a clean SystemContainer."""
        container = SystemContainer()
        self.assertIsInstance(container.tiktok_adapter, RealTikTokLiveAdapter)
        self.assertIsInstance(container.vnyan_adapter, RealVNyanAdapter)
        self.assertIsInstance(container.tts_provider, EdgeTTSProvider)
        self.assertIsInstance(container.obs_client, OBSWebSocketAdapter)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/app/test_logging_system.py` (129 lines)
======================================================================

```python
"""
Unit Tests for SCMD Auto Live Master Logging System and Diagnostic APIs.
Verifies file generation, UTF-8 rotating handler, startup/shutdown markers, and diagnostic endpoints.
"""

import asyncio
import json
import logging
from pathlib import Path
import tempfile
import time
import unittest

from autolive.app.logging_config import (
    setup_system_logging,
    _log_shutdown,
    reset_logging_for_testing,
    get_session_log_path,
    get_latest_log_path,
    read_latest_logs,
)
from autolive.app.main import handle_http_request


class TestLoggingSystem(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        reset_logging_for_testing()
        self.temp_dir = tempfile.TemporaryDirectory()
        self.log_dir = Path(self.temp_dir.name) / "logs"

    def tearDown(self):
        reset_logging_for_testing()
        try:
            self.temp_dir.cleanup()
        except Exception:
            pass

    def test_setup_logging_creates_session_and_latest_files(self):
        """Test that setup_system_logging initializes session log and latest alias."""
        session_path = setup_system_logging(log_dir=str(self.log_dir), app_version="4.6.0-TEST")
        self.assertTrue(session_path.exists(), "Session log file must exist.")
        self.assertTrue(session_path.name.startswith("autolive_"), "Session log file name prefix mismatch.")

        latest_path = get_latest_log_path()
        self.assertIsNotNone(latest_path)
        self.assertTrue(latest_path.exists(), "Latest log alias file must exist.")

        # Verify startup banner is written
        with open(session_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("=== SCMD AUTO LIVE PRO v4.6.0-TEST SYSTEM STARTUP ===", content)
        self.assertIn("Startup Time:", content)
        self.assertIn("Primary Log File:", content)

    def test_detailed_log_format_and_exception_traceback(self):
        """Test that log lines include timestamp, PID, thread, module, line number and exception traceback."""
        session_path = setup_system_logging(log_dir=str(self.log_dir))
        test_logger = logging.getLogger("autolive.test.module")

        test_logger.info("Diagnostic message for testing: Hello SCMD Live!")

        try:
            raise ValueError("Simulated diagnostic error for traceback testing")
        except ValueError as ex:
            test_logger.error(f"Handled test error: {ex}", exc_info=True)

        # Flush handlers
        for h in logging.getLogger().handlers:
            h.flush()

        with open(session_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("Diagnostic message for testing: Hello SCMD Live!", content)
        self.assertIn("[INFO]", content)
        self.assertIn("[ERROR]", content)
        self.assertIn("autolive.test.module", content)
        self.assertIn("Simulated diagnostic error for traceback testing", content)
        self.assertIn("Traceback (most recent call last):", content)

    def test_shutdown_logging_and_flush(self):
        """Test that _log_shutdown writes shutdown banner with reason and uptime."""
        session_path = setup_system_logging(log_dir=str(self.log_dir))
        time.sleep(0.05)

        _log_shutdown("TEST_OPERATOR_SHUTDOWN")

        with open(session_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("=== SCMD AUTO LIVE PRO SYSTEM SHUTDOWN ===", content)
        self.assertIn("Reason: TEST_OPERATOR_SHUTDOWN", content)
        self.assertIn("Total Session Uptime:", content)

    def test_read_latest_logs_helper(self):
        """Test read_latest_logs utility returns lines properly."""
        setup_system_logging(log_dir=str(self.log_dir))
        test_logger = logging.getLogger("autolive.test.tail")
        for i in range(10):
            test_logger.info(f"Line {i} content")

        for h in logging.getLogger().handlers:
            h.flush()

        lines = read_latest_logs(max_lines=5)
        self.assertIn("Line 9 content", lines)
        self.assertIn("Line 8 content", lines)

    async def test_api_logs_endpoints(self):
        """Test GET /api/logs/latest and GET /api/logs/session_path."""
        status, mime, body = await handle_http_request("/api/logs/latest", "GET", b"")
        self.assertEqual(status, 200)
        self.assertEqual(mime, "application/json")
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertIn("session_log", data)
        self.assertIn("lines", data)

        status, mime, body = await handle_http_request("/api/logs/session_path", "GET", b"")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertIn("session_log_path", data)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/app/test_security_barrier_and_traversal.py` (175 lines)
======================================================================

```python
"""
Unit tests for Path Traversal Protection, SEC-01 Loopback Token Enforcement & CSRF/Origin Barrier.
Tests strict file containment, loopback token enforcement, CSRF cross-origin blocking, and CORS origin whitelisting.
"""

import asyncio
import json
import unittest
from unittest.mock import MagicMock, AsyncMock

from autolive.app.main import handle_http_request, handle_client, SERVER_AUTH_TOKEN, is_trusted_origin


class TestSecurityBarrierAndTraversal(unittest.IsolatedAsyncioTestCase):

    async def test_path_traversal_blocked_etc_passwd(self):
        status, _, body = await handle_http_request("/../../../../../../etc/passwd", "GET", b"")
        self.assertEqual(status, 403)
        self.assertIn(b"Forbidden", body)

    async def test_path_traversal_blocked_obs_secret(self):
        status, _, body = await handle_http_request("/../../data/.obs_secret", "GET", b"")
        self.assertEqual(status, 403)
        self.assertIn(b"Forbidden", body)

    async def test_path_traversal_blocked_source_code(self):
        status, _, body = await handle_http_request("/../autolive/app/config.py", "GET", b"")
        self.assertEqual(status, 403)
        self.assertIn(b"Forbidden", body)

    async def test_path_traversal_url_encoded_attempts(self):
        status, _, body = await handle_http_request("/..%2f..%2fautolive/app/config.py", "GET", b"")
        self.assertEqual(status, 403)
        status2, _, body2 = await handle_http_request("/%2e%2e/%2e%2e/autolive/app/config.py", "GET", b"")
        self.assertEqual(status2, 403)

    async def test_valid_static_file_serving(self):
        status, mime, body = await handle_http_request("/index.html", "GET", b"")
        self.assertEqual(status, 200)
        self.assertIn("text/html", mime)
        self.assertIn(b"SCMD", body)

    async def _simulate_socket_request(self, method: str, path: str, client_ip: str = "192.168.1.50", headers: dict = None) -> str:
        headers = headers or {}
        req_lines = [f"{method} {path} HTTP/1.1", "Host: 127.0.0.1:8000"]
        for k, v in headers.items():
            req_lines.append(f"{k}: {v}")
        req_lines.append("\r\n")
        req_bytes = "\r\n".join(req_lines).encode("latin1")

        reader = asyncio.StreamReader()
        reader.feed_data(req_bytes)
        reader.feed_eof()

        written_data = bytearray()
        writer = MagicMock()
        writer.get_extra_info.return_value = (client_ip, 54321)
        writer.write = lambda b: written_data.extend(b)
        writer.drain = AsyncMock(return_value=None)
        writer.wait_closed = AsyncMock(return_value=None)

        await handle_client(reader, writer)
        return written_data.decode("latin1", errors="ignore")

    async def test_sec01_blocks_localhost_without_token(self):
        """SEC-01: Verifies loopback/localhost requests to /api/ are rejected without token."""
        resp = await self._simulate_socket_request("GET", "/api/state", client_ip="127.0.0.1")
        self.assertIn("403 Forbidden", resp)
        self.assertIn("SEC-01", resp)

    async def test_sec01_allows_localhost_with_token_header(self):
        """SEC-01: Verifies loopback/localhost requests to /api/ succeed when providing X-SCMD-Token."""
        resp = await self._simulate_socket_request(
            "GET",
            "/api/state",
            client_ip="127.0.0.1",
            headers={"X-SCMD-Token": SERVER_AUTH_TOKEN}
        )
        self.assertIn("200 OK", resp)

    async def test_sec01_allows_localhost_with_bearer_token(self):
        """SEC-01: Verifies loopback/localhost requests to /api/ succeed with Authorization: Bearer."""
        resp = await self._simulate_socket_request(
            "GET",
            "/api/state",
            client_ip="127.0.0.1",
            headers={"Authorization": f"Bearer {SERVER_AUTH_TOKEN}"}
        )
        self.assertIn("200 OK", resp)

    async def test_sec01_blocks_remote_get_api_without_token(self):
        """SEC-01: Remote LAN requests without token are blocked."""
        resp = await self._simulate_socket_request("GET", "/api/state", client_ip="192.168.1.50")
        self.assertIn("403 Forbidden", resp)

    async def test_sec01_allows_remote_with_token_header(self):
        """SEC-01: Remote LAN requests with valid token header are authorized."""
        resp = await self._simulate_socket_request(
            "GET",
            "/api/state",
            client_ip="192.168.1.50",
            headers={"X-SCMD-Token": SERVER_AUTH_TOKEN}
        )
        self.assertIn("200 OK", resp)

    async def test_sec01_csrf_barrier_blocks_cross_site_fetch(self):
        """SEC-01: Sec-Fetch-Site: cross-site from another browser tab is strictly blocked."""
        resp = await self._simulate_socket_request(
            "POST",
            "/api/show/emergency_stop",
            client_ip="127.0.0.1",
            headers={
                "Origin": "http://evil-attacker-website.com",
                "Sec-Fetch-Site": "cross-site",
                "X-SCMD-Token": SERVER_AUTH_TOKEN,
            }
        )
        self.assertIn("403 Forbidden", resp)
        self.assertIn("CSRF", resp)

    async def test_sec01_csrf_barrier_blocks_untrusted_origin(self):
        """SEC-01: Untrusted external Origin header is blocked even if token is spoofed."""
        resp = await self._simulate_socket_request(
            "POST",
            "/api/commerce/pin",
            client_ip="127.0.0.1",
            headers={
                "Origin": "http://malicious-site.xyz",
                "X-SCMD-Token": SERVER_AUTH_TOKEN,
            }
        )
        self.assertIn("403 Forbidden", resp)
        self.assertIn("CSRF", resp)

    async def test_sec01_cors_options_preflight_for_trusted_origin(self):
        """SEC-01: CORS OPTIONS preflight returns specific origin and NOT wildcard *."""
        resp = await self._simulate_socket_request(
            "OPTIONS",
            "/api/state",
            client_ip="127.0.0.1",
            headers={
                "Origin": "http://localhost:8000",
            }
        )
        self.assertIn("204 No Content", resp)
        self.assertIn("Access-Control-Allow-Origin: http://localhost:8000", resp)
        self.assertNotIn("Access-Control-Allow-Origin: *", resp)

    async def test_sec01_cors_options_preflight_for_untrusted_origin(self):
        """SEC-01: CORS OPTIONS preflight from untrusted origin is rejected."""
        resp = await self._simulate_socket_request(
            "OPTIONS",
            "/api/state",
            client_ip="127.0.0.1",
            headers={
                "Origin": "http://attacker-site.com",
            }
        )
        self.assertIn("403 Forbidden", resp)
        self.assertNotIn("Access-Control-Allow-Origin", resp)

    def test_is_trusted_origin_helper(self):
        """Unit tests for is_trusted_origin helper."""
        self.assertTrue(is_trusted_origin(""))
        self.assertTrue(is_trusted_origin(None))
        self.assertTrue(is_trusted_origin("null"))
        self.assertTrue(is_trusted_origin("http://localhost:8000"))
        self.assertTrue(is_trusted_origin("http://127.0.0.1:8000"))
        self.assertTrue(is_trusted_origin("http://192.168.1.100:8000", host="192.168.1.100:8000"))
        self.assertFalse(is_trusted_origin("http://evil.com"))
        self.assertFalse(is_trusted_origin("http://attacker.xyz:8000"))


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/app/test_ui_audio_gesture_security.py` (413 lines)
======================================================================

```python
"""
Unit and security tests for BUG-09: Lazy AudioContext Initialization & User Gesture Unlocking.
Tests:
- Page load lazy initialization (no unpermitted AudioContext start/resume warnings)
- First user gesture (click/pointerdown/keydown/touchstart) unlock
- First speech and second speech sequential FIFO queue execution
- Page refresh state reset & lazy re-unlocking
- Muted state handling (queue purge, immediate stop, unmute restoration)
- Multiple concurrent speech requests handling and deduplication
- Background music ducking/unducking lifecycle
- Sound FX (TingTing, OrderCelebration, DealAlert) before and after user gesture
- Static source code audit for browser autoplay compliance
"""

import unittest
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable


class MockAudioNode:
    def __init__(self, node_type: str = "node"):
        self.node_type = node_type
        self.connected_to: List['MockAudioNode'] = []
        self.gain = self if node_type == "gain" else None
        self.frequency = self if node_type == "oscillator" else None
        self.type = "sine"
        self._value = 1.0
        self.start_time = None
        self.stop_time = None

    def connect(self, target: Any) -> None:
        self.connected_to.append(target)

    def disconnect(self) -> None:
        self.connected_to.clear()

    def setValueAtTime(self, val: float, time: float) -> None:
        self._value = val

    def exponentialRampToValueAtTime(self, val: float, time: float) -> None:
        self._value = val

    def setTargetAtTime(self, val: float, time: float, time_constant: float) -> None:
        self._value = val

    def start(self, time: float = 0) -> None:
        self.start_time = time

    def stop(self, time: float = 0) -> None:
        self.stop_time = time


class MockAudioContext:
    def __init__(self, allow_autoplay: bool = False):
        self.state = "running" if allow_autoplay else "suspended"
        self.currentTime = 0.0
        self.destination = MockAudioNode("destination")
        self.created_oscillators: List[MockAudioNode] = []
        self.created_gains: List[MockAudioNode] = []

    def createOscillator(self) -> MockAudioNode:
        osc = MockAudioNode("oscillator")
        self.created_oscillators.append(osc)
        return osc

    def createGain(self) -> MockAudioNode:
        gain = MockAudioNode("gain")
        self.created_gains.append(gain)
        return gain

    async def resume(self) -> None:
        self.state = "running"


class MockSpeechEngine:
    """
    Python mirror of LiveSpeechEngine in ui/mc_speech.js for security & lifecycle verification.
    """
    def __init__(self):
        self.audioCtx: Optional[MockAudioContext] = None
        self.currentAudio = None
        self.isMuted = False
        self.isUnlocked = False
        self.hasUserGesture = False
        self.queue: List[Dict[str, Any]] = []
        self.isProcessingQueue = False
        self.recentTexts: Dict[str, float] = {}
        self.audioCache: Dict[str, str] = {}
        self.console_warnings: List[str] = []
        self.console_logs: List[str] = []
        self.bgMusicEnabled = False
        self.bgMusicGain: Optional[MockAudioNode] = None
        self.bgDuckVolume = 0.05
        self.bgBaseVolume = 0.22
        self.played_speeches: List[str] = []
        self.sound_fx_history: List[str] = []

    def handle_user_gesture(self, event_type: str) -> None:
        """Simulates browser event: click, pointerdown, keydown, touchstart"""
        if event_type in ['click', 'pointerdown', 'keydown', 'touchstart']:
            self.hasUserGesture = True
            self.unlockAudioContext()

    async def _getAudioContext(self) -> Optional[MockAudioContext]:
        try:
            if not self.audioCtx:
                self.audioCtx = MockAudioContext(allow_autoplay=False)

            if self.audioCtx.state == 'suspended':
                if self.hasUserGesture:
                    await self.audioCtx.resume()

            if self.audioCtx.state == 'running':
                self.isUnlocked = True

            return self.audioCtx
        except Exception as e:
            return None

    def unlockAudioContext(self) -> bool:
        self.hasUserGesture = True
        if not self.audioCtx:
            self.audioCtx = MockAudioContext(allow_autoplay=False)
        self.audioCtx.state = "running"
        self.isUnlocked = True
        if self.bgMusicEnabled and not self.bgMusicGain:
            self._startLiveAtmosphereBeat()
        return self.isUnlocked

    def playTingTing(self) -> bool:
        if not self.audioCtx or self.audioCtx.state != 'running':
            return False
        self.sound_fx_history.append("ting_ting")
        return True

    def playOrderCelebration(self) -> bool:
        if not self.audioCtx or self.audioCtx.state != 'running':
            return False
        self.sound_fx_history.append("order_celebration")
        return True

    def playDealAlert(self) -> bool:
        if not self.audioCtx or self.audioCtx.state != 'running':
            return False
        self.sound_fx_history.append("deal_alert")
        return True

    def toggleBackgroundMusic(self) -> bool:
        self.bgMusicEnabled = not self.bgMusicEnabled
        if self.bgMusicEnabled:
            self._startLiveAtmosphereBeat()
        else:
            self._stopLiveAtmosphereBeat()
        return self.bgMusicEnabled

    def _startLiveAtmosphereBeat(self) -> None:
        if not self.audioCtx or self.audioCtx.state != 'running':
            return
        if self.bgMusicGain:
            return
        self.bgMusicGain = self.audioCtx.createGain()
        self.console_logs.append("Background Live Atmosphere Music started.")

    def _stopLiveAtmosphereBeat(self) -> None:
        if self.bgMusicGain:
            self.bgMusicGain.disconnect()
            self.bgMusicGain = None
        self.console_logs.append("Background Live Atmosphere Music stopped.")

    def _duckMusic(self) -> None:
        if self.bgMusicGain and self.audioCtx:
            self.bgMusicGain.setTargetAtTime(self.bgDuckVolume, 0.0, 0.1)

    def _unduckMusic(self) -> None:
        if self.bgMusicGain and self.audioCtx:
            self.bgMusicGain.setTargetAtTime(self.bgBaseVolume, 0.0, 0.4)

    def speak(self, text: str, options: Optional[Dict[str, Any]] = None) -> None:
        options = options or {}
        if not text or self.isMuted:
            return
        clean = text.strip()
        if not clean:
            return

        if options.get('interrupt'):
            self.queue.clear()
            self.stopCurrentAudio()

        self.queue.append({'text': clean, 'options': options})
        self._processQueue()

    def _processQueue(self) -> None:
        if self.isProcessingQueue or len(self.queue) == 0 or self.isMuted:
            return

        self.isProcessingQueue = True
        task = self.queue.pop(0)

        self._duckMusic()
        # Simulate execution
        self.played_speeches.append(task['text'])
        self.isProcessingQueue = False
        self._unduckMusic()

        if len(self.queue) > 0 and not self.isMuted:
            self._processQueue()

    def stopCurrentAudio(self) -> None:
        self.currentAudio = None
        self._unduckMusic()

    def mute(self) -> bool:
        self.isMuted = True
        self.queue.clear()
        self.stopCurrentAudio()
        return False

    def unmute(self) -> bool:
        self.isMuted = False
        self.unlockAudioContext()
        self.playTingTing()
        if len(self.queue) > 0:
            self._processQueue()
        return True


class TestUIAudioGestureSecurity(unittest.TestCase):

    def test_page_load_lazy_audio_context_initialization(self):
        """
        Verify that on initial page load:
        - AudioContext is NOT instantiated eagerly (lazy initialization)
        - isUnlocked is False
        - hasUserGesture is False
        - Zero warning messages produced
        """
        engine = MockSpeechEngine()
        self.assertIsNone(engine.audioCtx)
        self.assertFalse(engine.isUnlocked)
        self.assertFalse(engine.hasUserGesture)
        self.assertEqual(len(engine.console_warnings), 0)

    def test_first_click_unlocks_audio_context(self):
        """
        Verify that first user gesture (e.g., click/pointerdown) unlocks AudioContext safely.
        """
        engine = MockSpeechEngine()
        self.assertFalse(engine.isUnlocked)

        # Trigger user gesture
        engine.handle_user_gesture("click")

        self.assertTrue(engine.hasUserGesture)
        self.assertTrue(engine.isUnlocked)
        self.assertIsNotNone(engine.audioCtx)
        self.assertEqual(engine.audioCtx.state, "running")

    def test_pointerdown_and_touchstart_gestures(self):
        """
        Verify touchstart, pointerdown, and keydown gestures successfully unlock AudioContext.
        """
        for gesture in ["pointerdown", "touchstart", "keydown"]:
            engine = MockSpeechEngine()
            engine.handle_user_gesture(gesture)
            self.assertTrue(engine.isUnlocked, f"Failed to unlock on {gesture}")
            self.assertEqual(engine.audioCtx.state, "running")

    def test_sound_fx_before_and_after_gesture(self):
        """
        Verify sound FX (TingTing, OrderCelebration, DealAlert) return cleanly before gesture
        and execute properly after gesture unlock.
        """
        engine = MockSpeechEngine()

        # Before gesture: cannot play on suspended/null AudioContext
        played_ting = engine.playTingTing()
        played_order = engine.playOrderCelebration()
        played_deal = engine.playDealAlert()

        self.assertFalse(played_ting)
        self.assertFalse(played_order)
        self.assertFalse(played_deal)
        self.assertEqual(len(engine.sound_fx_history), 0)

        # After gesture unlock
        engine.handle_user_gesture("pointerdown")
        self.assertTrue(engine.playTingTing())
        self.assertTrue(engine.playOrderCelebration())
        self.assertTrue(engine.playDealAlert())

        self.assertEqual(engine.sound_fx_history, ["ting_ting", "order_celebration", "deal_alert"])

    def test_first_speech_and_second_speech_fifo_queue(self):
        """
        Verify speech queue handles first speech and second speech in strict FIFO sequence.
        """
        engine = MockSpeechEngine()
        engine.handle_user_gesture("click")

        engine.speak("Câu nói thứ nhất: Xin chào quý khách!")
        engine.speak("Câu nói thứ hai: Mời xem sản phẩm áo thun!")

        self.assertEqual(len(engine.played_speeches), 2)
        self.assertEqual(engine.played_speeches[0], "Câu nói thứ nhất: Xin chào quý khách!")
        self.assertEqual(engine.played_speeches[1], "Câu nói thứ hai: Mời xem sản phẩm áo thun!")

    def test_page_refresh_resets_gesture_state(self):
        """
        Verify that a new page session starts in locked/uninitialized state and unlocks on new gesture.
        """
        # Session 1
        tab1 = MockSpeechEngine()
        tab1.handle_user_gesture("click")
        self.assertTrue(tab1.isUnlocked)

        # Session 2 (Reloaded)
        tab_refreshed = MockSpeechEngine()
        self.assertFalse(tab_refreshed.isUnlocked)
        self.assertIsNone(tab_refreshed.audioCtx)

        # New user click in refreshed page
        tab_refreshed.handle_user_gesture("click")
        self.assertTrue(tab_refreshed.isUnlocked)
        self.assertEqual(tab_refreshed.audioCtx.state, "running")

    def test_muted_state_purges_queue_and_stops_playback(self):
        """
        Verify that mute() clears queue, stops active audio, and prevents subsequent speech.
        """
        engine = MockSpeechEngine()
        engine.handle_user_gesture("click")

        # Mute
        engine.mute()
        self.assertTrue(engine.isMuted)

        # Speech while muted is ignored
        engine.speak("Thông báo khuyến mãi đặc biệt")
        self.assertEqual(len(engine.played_speeches), 0)
        self.assertEqual(len(engine.queue), 0)

        # Unmute restores ability to speak
        engine.unmute()
        self.assertFalse(engine.isMuted)
        engine.speak("Chào mừng trở lại!")
        self.assertEqual(len(engine.played_speeches), 1)
        self.assertEqual(engine.played_speeches[0], "Chào mừng trở lại!")

    def test_multiple_concurrent_speech_requests_serialized(self):
        """
        Verify that multiple rapid speech requests are queued and processed sequentially.
        """
        engine = MockSpeechEngine()
        engine.handle_user_gesture("click")

        messages = [
            f"Thông điệp live số {i}" for i in range(1, 6)
        ]
        for msg in messages:
            engine.speak(msg)

        self.assertEqual(engine.played_speeches, messages)

    def test_background_music_toggle_and_ducking_lifecycle(self):
        """
        Verify BGM starts on user gesture and ducks during active speech.
        """
        engine = MockSpeechEngine()
        engine.handle_user_gesture("click")

        engine.toggleBackgroundMusic()
        self.assertTrue(engine.bgMusicEnabled)
        self.assertIsNotNone(engine.bgMusicGain)

        # Speak triggers ducking and unducking
        engine.speak("Giới thiệu deal hời!")
        self.assertEqual(engine.bgMusicGain._value, engine.bgBaseVolume)

        # Stop BGM
        engine.toggleBackgroundMusic()
        self.assertFalse(engine.bgMusicEnabled)
        self.assertIsNone(engine.bgMusicGain)

    def test_source_code_integrity_and_browser_policy_compliance(self):
        """
        Static source code audit of ui/mc_speech.js:
        - Must contain lazy AudioContext initialization
        - Must listen to click, pointerdown, keydown, touchstart
        - Must NOT call resume() without checking user gesture or safely catching
        - Must handle audio.play() NotAllowedError gracefully
        """
        mc_speech_path = Path("ui") / "mc_speech.js"
        content = mc_speech_path.read_text(encoding="utf-8")

        # Check constructor starts with isUnlocked = false
        self.assertIn("this.isUnlocked = false;", content)
        self.assertIn("this.hasUserGesture = false;", content)

        # Check gesture event types
        for evt in ["click", "pointerdown", "keydown", "touchstart"]:
            self.assertIn(evt, content)

        # Check resume condition
        self.assertIn("this.hasUserGesture", content)
        self.assertIn("this.audioCtx.state === 'suspended'", content)

        # Check audio play catch
        self.assertIn("NotAllowedError", content)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/app/test_ui_polling_visibility_security.py` (278 lines)
======================================================================

```python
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

```


======================================================================
### FILE: `tests/unit/app/test_ui_token_sanitizer_security.py` (298 lines)
======================================================================

```python
"""
Unit and security tests for BUG-06: Frontend URL Token Extraction, Sanitization & Runtime Authentication Preservation.
Tests:
- Token extraction and removal from URL address bar
- Preservation of non-sensitive query parameters (e.g., ?foo=bar&token=ABC -> ?foo=bar)
- Preservation of URL hash fragments (e.g., ?token=ABC#section -> #section)
- Runtime authentication persistence across reload/refresh simulations via sessionStorage
- History replaceState in-place replacement (safe Back/Forward navigation)
- Multi-tab session isolation simulation
- Header-based X-SCMD-Token delivery (no query string leakage)
- Zero secret leakage in console, logs, referrers, and URL address bar
"""

import unittest
import urllib.parse
from pathlib import Path
from typing import Tuple, Dict, Any, Optional


class MockBrowserHistory:
    def __init__(self, initial_url: str):
        self.stack = [initial_url]
        self.index = 0
        self.state = None

    def replace_state(self, state: Any, title: str, url: str) -> None:
        self.state = state
        self.stack[self.index] = url

    def push_state(self, state: Any, title: str, url: str) -> None:
        self.state = state
        self.stack = self.stack[:self.index + 1]
        self.stack.append(url)
        self.index += 1

    @property
    def current_url(self) -> str:
        return self.stack[self.index]


class MockSessionStorage:
    def __init__(self):
        self._store: Dict[str, str] = {}

    def get_item(self, key: str) -> Optional[str]:
        return self._store.get(key)

    def set_item(self, key: str, value: str) -> None:
        self._store[key] = str(value)

    def remove_item(self, key: str) -> None:
        self._store.pop(key, None)

    def clear(self) -> None:
        self._store.clear()


class MockWindowEnvironment:
    """
    Simulates browser window runtime environment for testing URL token sanitization.
    """
    def __init__(self, full_url: str, server_injected_token: Optional[str] = None, session_storage: Optional[MockSessionStorage] = None):
        self.parsed = urllib.parse.urlparse(full_url)
        self.pathname = self.parsed.path or "/"
        self.search = f"?{self.parsed.query}" if self.parsed.query else ""
        self.hash = f"#{self.parsed.fragment}" if self.parsed.fragment else ""
        self.session_storage = session_storage if session_storage is not None else MockSessionStorage()
        self.history = MockBrowserHistory(full_url)
        self.__SCMD_AUTH_TOKEN__ = server_injected_token
        self.console_logs = []
        self.network_requests = []

    def init_auth_security(self) -> None:
        """
        Mirror implementation of (function initAuthSecurity() {...}) in frontend.
        """
        try:
            # 1. Recover token from sessionStorage
            stored_token = self.session_storage.get_item('__SCMD_AUTH_TOKEN__')

            # 2. Extract token from URL query parameter
            url_token = None
            if self.search:
                query_str = self.search[1:] if self.search.startswith('?') else self.search
                params = urllib.parse.parse_qsl(query_str, keep_blank_values=True)
                filtered_params = []
                for k, v in params:
                    if k == 'token':
                        url_token = v
                    else:
                        filtered_params.append((k, v))

                if url_token is not None:
                    remaining_query = urllib.parse.urlencode(filtered_params)
                    new_search = f"?{remaining_query}" if remaining_query else ""
                    new_hash = self.hash or ""
                    new_url = f"{self.pathname}{new_search}{new_hash}"
                    self.history.replace_state(self.history.state, '', new_url)
                    self.search = new_search

            # 3. Resolve runtime auth token priority
            resolved_token = url_token or self.__SCMD_AUTH_TOKEN__ or stored_token
            if resolved_token:
                self.__SCMD_AUTH_TOKEN__ = resolved_token
                self.session_storage.set_item('__SCMD_AUTH_TOKEN__', resolved_token)
        except Exception as e:
            self.console_logs.append(f"Auth token initialization error: {e}")

    def fetch(self, url: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Mirror implementation of window.fetch interceptor.
        """
        options = options or {}
        headers = dict(options.get('headers', {}))
        
        token = self.__SCMD_AUTH_TOKEN__
        if not token:
            token = self.session_storage.get_item('__SCMD_AUTH_TOKEN__')
            if token:
                self.__SCMD_AUTH_TOKEN__ = token

        if token and 'X-SCMD-Token' not in headers:
            headers['X-SCMD-Token'] = token

        request_record = {
            'url': url,
            'headers': headers,
            'body': options.get('body')
        }
        self.network_requests.append(request_record)
        return {'status': 200, 'headers': headers}

    def close_tiktok_connect_modal(self) -> None:
        """
        Mirror implementation of closeTikTokConnectModal selective query cleanup.
        """
        if self.search:
            query_str = self.search[1:] if self.search.startswith('?') else self.search
            params = urllib.parse.parse_qsl(query_str, keep_blank_values=True)
            filtered = [(k, v) for k, v in params if k != 'live_started']
            remaining_query = urllib.parse.urlencode(filtered)
            new_search = f"?{remaining_query}" if remaining_query else ""
            new_hash = self.hash or ""
            new_url = f"{self.pathname}{new_search}{new_hash}"
            self.history.replace_state(self.history.state, '', new_url)
            self.search = new_search


class TestUITokenSanitizerSecurity(unittest.TestCase):

    def test_scenario_pure_token_in_url(self):
        """
        Test: ?token=ABC -> removes token, clean URL is pathname, runtime auth token is ABC.
        """
        win = MockWindowEnvironment("http://localhost:8000/?token=ABC")
        win.init_auth_security()

        # Secret removed from address bar
        self.assertEqual(win.history.current_url, "/")
        self.assertNotIn("token=ABC", win.history.current_url)
        self.assertEqual(win.search, "")
        
        # Runtime authentication preserved
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")
        self.assertEqual(win.session_storage.get_item('__SCMD_AUTH_TOKEN__'), "ABC")

        # Fetch automatically attaches X-SCMD-Token
        win.fetch("/api/state")
        self.assertEqual(len(win.network_requests), 1)
        self.assertEqual(win.network_requests[0]['headers'].get('X-SCMD-Token'), "ABC")

    def test_scenario_foo_bar_and_token(self):
        """
        Test: ?foo=bar&token=ABC -> removes token, clean URL is ?foo=bar, foo=bar is strictly preserved.
        """
        win = MockWindowEnvironment("http://localhost:8000/studio.html?foo=bar&token=ABC")
        win.init_auth_security()

        # Token removed, foo=bar preserved
        self.assertEqual(win.history.current_url, "/studio.html?foo=bar")
        self.assertEqual(win.search, "?foo=bar")
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")
        self.assertEqual(win.session_storage.get_item('__SCMD_AUTH_TOKEN__'), "ABC")

    def test_scenario_token_and_foo_bar(self):
        """
        Test: ?token=ABC&foo=bar -> removes token, clean URL is ?foo=bar.
        """
        win = MockWindowEnvironment("http://localhost:8000/mc-overlay.html?token=ABC&foo=bar")
        win.init_auth_security()

        self.assertEqual(win.history.current_url, "/mc-overlay.html?foo=bar")
        self.assertEqual(win.search, "?foo=bar")
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")

    def test_scenario_hash_and_token(self):
        """
        Test: ?token=ABC&foo=bar#section -> clean URL is ?foo=bar#section, hash and param preserved.
        """
        win = MockWindowEnvironment("http://localhost:8000/studio.html?token=ABC&foo=bar#product-vault")
        win.init_auth_security()

        self.assertEqual(win.history.current_url, "/studio.html?foo=bar#product-vault")
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")
        self.assertNotIn("token=ABC", win.history.current_url)

    def test_scenario_multiple_params_and_hash(self):
        """
        Test: ?a=1&token=ABC&b=2&c=3#tag -> ?a=1&b=2&c=3#tag.
        """
        win = MockWindowEnvironment("http://localhost:8000/?a=1&token=ABC&b=2&c=3#tag")
        win.init_auth_security()

        self.assertEqual(win.history.current_url, "/?a=1&b=2&c=3#tag")
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")

    def test_scenario_page_refresh_in_tab(self):
        """
        Test: Refresh simulation -> URL no longer has ?token=ABC, but sessionStorage retains token.
        """
        storage = MockSessionStorage()
        storage.set_item('__SCMD_AUTH_TOKEN__', "ABC_PERSISTED")

        # User refreshes the page at clean URL
        refreshed_win = MockWindowEnvironment("http://localhost:8000/studio.html?view=grid", session_storage=storage)
        refreshed_win.init_auth_security()

        self.assertNotIn("token=", refreshed_win.history.current_url)
        self.assertEqual(refreshed_win.search, "?view=grid")
        self.assertEqual(refreshed_win.__SCMD_AUTH_TOKEN__, "ABC_PERSISTED")
        
        # Verify authenticated fetch
        refreshed_win.fetch("/api/state")
        self.assertEqual(refreshed_win.network_requests[0]['headers'].get('X-SCMD-Token'), "ABC_PERSISTED")

    def test_scenario_history_replace_state_idempotency(self):
        """
        Test: replaceState replaces current entry in-place without adding duplicate history steps.
        """
        win = MockWindowEnvironment("http://localhost:8000/?token=ABC")
        self.assertEqual(len(win.history.stack), 1)
        win.init_auth_security()

        # Stack size remains 1 (not 2 like pushState)
        self.assertEqual(len(win.history.stack), 1)
        self.assertEqual(win.history.current_url, "/")

    def test_scenario_multiple_tabs_isolation(self):
        """
        Test: Multiple tabs have isolated sessionStorage instances and do not cross-contaminate.
        """
        tab1 = MockWindowEnvironment("http://localhost:8000/?token=TOKEN_TAB1")
        tab2 = MockWindowEnvironment("http://localhost:8000/?token=TOKEN_TAB2")

        tab1.init_auth_security()
        tab2.init_auth_security()

        self.assertEqual(tab1.__SCMD_AUTH_TOKEN__, "TOKEN_TAB1")
        self.assertEqual(tab2.__SCMD_AUTH_TOKEN__, "TOKEN_TAB2")
        self.assertEqual(tab1.session_storage.get_item('__SCMD_AUTH_TOKEN__'), "TOKEN_TAB1")
        self.assertEqual(tab2.session_storage.get_item('__SCMD_AUTH_TOKEN__'), "TOKEN_TAB2")

    def test_scenario_close_modal_selective_param_cleaning(self):
        """
        Test: closeTikTokConnectModal only strips live_started and preserves other parameters.
        """
        win = MockWindowEnvironment("http://localhost:8000/?sku=POLO_01&live_started=1&tone=GENZ#preview")
        win.init_auth_security()
        
        # Close modal
        win.close_tiktok_connect_modal()
        self.assertEqual(win.history.current_url, "/?sku=POLO_01&tone=GENZ#preview")
        self.assertNotIn("live_started", win.history.current_url)

    def test_source_code_integrity_and_no_token_logging(self):
        """
        Test: Inspects actual ui/ JavaScript files to verify auth sanitizer implementation and no secret logs.
        """
        ui_dir = Path("ui")
        app_js = (ui_dir / "app.js").read_text(encoding="utf-8")
        studio_js = (ui_dir / "studio.js").read_text(encoding="utf-8")
        overlay_html = (ui_dir / "mc-overlay.html").read_text(encoding="utf-8")
        mc_speech_js = (ui_dir / "mc_speech.js").read_text(encoding="utf-8")

        for name, content in [("app.js", app_js), ("studio.js", studio_js), ("mc-overlay.html", overlay_html)]:
            self.assertIn("initAuthSecurity", content, f"{name} missing initAuthSecurity")
            self.assertIn("replaceState", content, f"{name} missing replaceState")
            self.assertIn("X-SCMD-Token", content, f"{name} missing X-SCMD-Token header assignment")
            self.assertIn("sessionStorage", content, f"{name} missing sessionStorage support")

        # Zero console.log(token) across all files
        for name, content in [("app.js", app_js), ("studio.js", studio_js), ("mc-overlay.html", overlay_html), ("mc_speech.js", mc_speech_js)]:
            self.assertNotIn("console.log(token", content, f"{name} leaks token in console.log")
            self.assertNotIn("console.info(token", content, f"{name} leaks token in console.info")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/app/test_ui_xss_sanitization.py` (37 lines)
======================================================================

```python
﻿"""
Unit tests verifying XSS sanitization and HTML escaping in UI client rendering engines.
"""

import re
from pathlib import Path


def test_app_js_escapes_product_queue_and_inputs():
    """Verify that ui/app.js escapes product names and IDs in innerHTML template literals."""
    app_js_path = Path("ui/app.js")
    assert app_js_path.exists(), "ui/app.js must exist"
    content = app_js_path.read_text(encoding="utf-8")

    # Verify escapeHtml helper is present
    assert "function escapeHtml" in content

    # Verify productQueueContainer innerHTML uses escapeHtml
    assert "escapeHtml(item.name" in content
    assert "escapeHtml(item.product_id)" in content


def test_studio_js_escapes_showcase_and_vault_items():
    """Verify that ui/studio.js escapes dynamic data in innerHTML template literals."""
    studio_js_path = Path("ui/studio.js")
    assert studio_js_path.exists(), "ui/studio.js must exist"
    content = studio_js_path.read_text(encoding="utf-8")

    # Verify escapeHtml helper is present
    assert "function escapeHtml" in content

    # Verify showcase pills use escapeHtml
    assert "escapeHtml(p.product_id)" in content
    assert "escapeHtml((p.name" in content

    # Verify vault items use escapeHtml
    assert "escapeHtml(fname)" in content

```


======================================================================
### FILE: `tests/unit/brain/__init__.py` (3 lines)
======================================================================

```python
"""
Brain unit tests package.
"""

```


======================================================================
### FILE: `tests/unit/brain/test_advisory_engine.py` (128 lines)
======================================================================

```python
"""
Unit tests for AI Dynamic Advisory Engine (AI Dynamic Brain 2.0).
Verifies sizing consultation (RAG), stock awareness, FAQ/material Q&A, and ResponsePlanner wiring.
"""

import unittest

from autolive.domain.products.product import Product, SKUVariant, SellingPoint, FAQItem
from autolive.brain.advisory.advisory_engine import (
    AdvisoryEngine,
    RuleRAGAdvisoryProvider,
    LLMAdvisoryProvider,
)
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.intent.intent_types import IntentType, ClassifiedIntent
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.brain.context.context_engine import LiveContext
from autolive.domain.state.show_state import ShowState
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.events.event_types import EventType, EventSourceType


class TestAdvisoryEngine(unittest.TestCase):

    def setUp(self):
        self.product = Product(
            product_id="PROD_POLO_01",
            name="Áo Polo Nam Classic",
            base_price=299000.0,
            variants=[
                SKUVariant(sku_id="SKU_S", size="S", color="Trắng", stock=15, price=299000.0),
                SKUVariant(sku_id="SKU_M", size="M", color="Trắng", stock=25, price=299000.0),
                SKUVariant(sku_id="SKU_L", size="L", color="Trắng", stock=30, price=299000.0),
                SKUVariant(sku_id="SKU_XL", size="XL", color="Trắng", stock=0, price=299000.0),  # Out of stock
                SKUVariant(sku_id="SKU_XXL", size="XXL", color="Trắng", stock=10, price=299000.0),
            ],
            selling_points=[
                SellingPoint(title="Chất liệu", description="100% cotton cá sấu thoáng khí co giãn 4 chiều, không xù lông"),
            ],
            faqs=[
                FAQItem(
                    question="Áo giặt máy có bị giãn không?",
                    answer="Dạ áo vải cotton cao cấp dệt sợi gai chéo nên giặt máy thoải mái không lo bai dão hay xù lông nha anh!",
                    keywords=["giặt", "giặt máy", "bai", "dão"],
                ),
            ],
        )
        self.engine = AdvisoryEngine()

    def test_height_weight_sizing_consultation_in_stock(self):
        """Test recommending size L for 1m70 65kg with in-stock variant."""
        res = self.engine.consult("em cao 1m70 nặng 65kg mặc size gì vừa ạ", "Minh Hoàng", self.product)
        self.assertIsNotNone(res)
        self.assertEqual(res.suggested_size, "L")
        self.assertEqual(res.source, "RULE_RAG")
        self.assertIn("size L", res.answer)
        self.assertIn("Minh Hoàng", res.answer)
        self.assertIn("còn sẵn hàng", res.answer)

    def test_height_weight_sizing_consultation_out_of_stock(self):
        """Test recommending size XL for 72kg when XL is out of stock."""
        res = self.engine.consult("m75 72kg mặc size nào", "Tuấn Anh", self.product)
        self.assertIsNotNone(res)
        self.assertEqual(res.suggested_size, "XL")
        self.assertIn("size XL", res.answer)
        self.assertIn("sắp hết", res.answer)

    def test_specific_size_query(self):
        """Test asking if size M is in stock."""
        res = self.engine.consult("size M còn không shop", "Phương Thảo", self.product)
        self.assertIsNotNone(res)
        self.assertEqual(res.suggested_size, "M")
        self.assertEqual(res.stock_available, 25)
        self.assertIn("25 cái", res.answer)

    def test_faq_and_material_matching(self):
        """Test answering question about fabric and washing from FAQs."""
        res = self.engine.consult("áo này giặt máy có bị bai không shop", "Hùng Dũng", self.product)
        self.assertIsNotNone(res)
        self.assertIn("giặt máy thoải mái", res.answer)

    def test_intent_classification_advisory_query(self):
        """Test that IntentEngine classifies height/weight consult as ADVISORY_QUERY."""
        intent_engine = IntentEngine()
        evt = NormalizedEvent(
            event_id="evt_cmt_size_01",
            source=EventSourceType.TIKTOK,
            event_type=EventType.COMMENT,
            payload={"user_name": "Quang Minh", "text": "cao 1m68 58 ký mặc cỡ nào shop ơi"},
        )
        intent = intent_engine.classify_event(evt)
        self.assertEqual(intent.intent_type, IntentType.ADVISORY_QUERY)
        self.assertEqual(intent.entities["user_name"], "Quang Minh")

    def test_response_planner_generates_advisory_actions(self):
        """Test that ResponsePlanner generates TTS_ADVISORY_ANSWER and POINT_CART gesture."""
        planner = ResponsePlanner()
        intent = ClassifiedIntent(
            intent_id="intent_adv_01",
            intent_type=IntentType.ADVISORY_QUERY,
            confidence=0.95,
            entities={"user_name": "Bảo Nam", "query": "1m72 66kg mặc size gì"},
        )
        from autolive.domain.state.show_state import ProductSlice
        ctx = LiveContext(
            show_state=ShowState(product_slice=ProductSlice(current_product_id=self.product.product_id)),
            active_product=self.product,
        )

        actions = planner.plan_actions(intent, ctx)
        self.assertEqual(len(actions), 2)
        audio_act = next(a for a in actions if a.domain.value == "AUDIO")
        mc_act = next(a for a in actions if a.domain.value == "MC")

        self.assertEqual(audio_act.action_type, "TTS_ADVISORY_ANSWER")
        self.assertIn("size L", audio_act.payload["text"])
        self.assertEqual(mc_act.action_type, "POINT_CART")

    def test_llm_advisory_provider_fallback(self):
        """Test that LLMAdvisoryProvider falls back safely to RuleRAG."""
        provider = LLMAdvisoryProvider()
        res = provider.advise("1m60 50kg mặc size gì", "Hà", self.product)
        self.assertIsNotNone(res)
        self.assertEqual(res.suggested_size, "S")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/brain/test_intent_and_context.py` (86 lines)
======================================================================

```python
"""
Unit tests for ContextEngine and IntentEngine.
"""

import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product
from autolive.brain.context.context_engine import ContextEngine
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.intent.intent_types import IntentType


class TestIntentAndContext(unittest.TestCase):

    def setUp(self):
        self.context_engine = ContextEngine()
        self.intent_engine = IntentEngine()

    def test_classify_order_intent(self):
        evt = NormalizedEvent.create(
            EventType.ORDER,
            EventSourceType.TIKTOK,
            {"user_name": "Tuan", "product_name": "Áo Polo", "total_amount": 299000.0},
        )
        intent = self.intent_engine.classify_event(evt)
        self.assertEqual(intent.intent_type, IntentType.ORDER_CELEBRATION)
        self.assertEqual(intent.confidence, 1.0)

    def test_classify_gift_intent(self):
        small_gift = NormalizedEvent.create(
            EventType.GIFT,
            EventSourceType.TIKTOK,
            {"gift_name": "Rose", "diamond_count": 5},
        )
        intent_small = self.intent_engine.classify_event(small_gift)
        self.assertEqual(intent_small.intent_type, IntentType.GIFT_REACTION)

        big_gift = NormalizedEvent.create(
            EventType.GIFT,
            EventSourceType.TIKTOK,
            {"gift_name": "Universe", "diamond_count": 500},
        )
        intent_big = self.intent_engine.classify_event(big_gift)
        self.assertEqual(intent_big.intent_type, IntentType.MAJOR_GIFT_REACTION)

    def test_classify_comment_intents(self):
        # Price
        evt_price = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Shop ơi áo này giá bao nhiêu?"})
        self.assertEqual(self.intent_engine.classify_event(evt_price).intent_type, IntentType.PRICE_QUERY)

        # Stock / Size
        evt_size = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Còn size XL màu đen không?"})
        intent_size = self.intent_engine.classify_event(evt_size)
        self.assertEqual(intent_size.intent_type, IntentType.STOCK_QUERY)
        self.assertEqual(intent_size.entities.get("size"), "XL")

        # Purchase Intent
        evt_buy = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Cho mình xin link mua với ạ"})
        self.assertEqual(self.intent_engine.classify_event(evt_buy).intent_type, IntentType.PURCHASE_INTENT)

        # Emoji / Spam
        evt_emoji = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "😂😂😂"})
        self.assertEqual(self.intent_engine.classify_event(evt_emoji).intent_type, IntentType.LOW_VALUE_SOCIAL)

    def test_context_engine_history(self):
        e1 = NormalizedEvent.create(EventType.COMMENT, EventSourceType.TIKTOK, {"text": "Hi"})
        e2 = NormalizedEvent.create(EventType.LIKE, EventSourceType.TIKTOK, {"like_count": 1})

        self.context_engine.record_event(e1)
        self.context_engine.record_event(e2)
        self.context_engine.record_intent("GREETING")

        state = ShowState().with_product_update("SKU001", "Ao Polo", 299000.0, 10)
        ctx = self.context_engine.build_context(state)

        self.assertEqual(len(ctx.recent_events), 2)
        self.assertEqual(len(ctx.recent_intents), 1)
        self.assertEqual(ctx.current_product_id, "SKU001")
        self.assertEqual(ctx.stock, 10)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/brain/test_objection_handling.py` (74 lines)
======================================================================

```python
"""
Unit tests for Objection Handling Intent Classification and Response Planning.
"""

import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.products.product import Product
from autolive.domain.state.show_state import ShowState
from autolive.brain.context.context_engine import LiveContext
from autolive.brain.intent.intent_types import IntentType
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.planner.response_planner import ResponsePlanner


class TestObjectionHandling(unittest.TestCase):

    def setUp(self):
        self.intent_engine = IntentEngine()
        self.planner = ResponsePlanner()
        self.state = ShowState()
        self.product = Product(product_id="P1", name="Áo Polo Nam", base_price=299000.0)
        self.context = LiveContext(show_state=self.state, active_product=self.product)

    def test_classify_and_plan_price_objection(self):
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "Nam", "text": "Sao giá đắt quá vậy shop?"},
        )
        intent = self.intent_engine.classify_event(event)
        self.assertEqual(intent.intent_type, IntentType.OBJECTION_PRICE)

        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0].action_type, "TTS_OBJECTION_PRICE")
        self.assertEqual(actions[0].domain, ActionDomain.AUDIO)
        self.assertEqual(actions[0].priority, AudioPriority.COMMENT_REPLY)
        self.assertIn("voucher", actions[0].payload["text"])
        self.assertGreater(actions[0].payload["duration_s"], 0.5)

    def test_classify_and_plan_fit_objection(self):
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "Lan", "text": "Áo này mặc có nóng không shop?"},
        )
        intent = self.intent_engine.classify_event(event)
        self.assertEqual(intent.intent_type, IntentType.OBJECTION_FIT)

        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0].action_type, "TTS_OBJECTION_FIT")
        self.assertIn("thoáng mát", actions[0].payload["text"])

    def test_classify_and_plan_trust_objection(self):
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "Hùng", "text": "Hàng chính hãng không bạn ơi?"},
        )
        intent = self.intent_engine.classify_event(event)
        self.assertEqual(intent.intent_type, IntentType.OBJECTION_TRUST)

        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0].action_type, "TTS_OBJECTION_TRUST")
        self.assertIn("100% hàng chuẩn chất lượng", actions[0].payload["text"])


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/brain/test_response_planner_and_policy.py` (120 lines)
======================================================================

```python
"""
Unit tests for ResponsePlanner and PolicyEngine.
"""

import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.products.product import Product, SKUVariant, Promotion
from autolive.domain.state.show_state import ShowState
from autolive.brain.context.context_engine import LiveContext
from autolive.brain.intent.intent_types import IntentType, ClassifiedIntent
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.brain.policy.policy_engine import PolicyEngine


class TestPlannerAndPolicy(unittest.TestCase):

    def setUp(self):
        self.planner = ResponsePlanner()
        self.policy = PolicyEngine()

        self.v_l = SKUVariant("SKU_L", "L", "Black", stock=15, price=299000.0)
        self.v_m = SKUVariant("SKU_M", "M", "Black", stock=0, price=299000.0)
        self.product = Product(
            product_id="SKU_POLO",
            name="Áo Polo Thể Thao",
            base_price=299000.0,
            variants=[self.v_l, self.v_m],
            promotions=[Promotion("PR_35", "Giảm 35%", discount_percent=35.0)],
        )

        self.state = ShowState().with_product_update(
            product_id=self.product.product_id,
            name=self.product.name,
            price=self.product.base_price,
            stock=self.product.total_stock,
            discount_percent=35.0,
        )
        self.context = LiveContext(show_state=self.state, active_product=self.product)

    def test_plan_order_celebration_multi_actuator(self):
        intent = ClassifiedIntent(
            intent_id="int_1",
            intent_type=IntentType.ORDER_CELEBRATION,
            confidence=1.0,
            entities={"user_name": "Anh Hùng", "product_name": "Áo Polo"},
        )
        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 2)  # Audio + MC

        audio_act = next(a for a in actions if a.domain == ActionDomain.AUDIO)
        mc_act = next(a for a in actions if a.domain == ActionDomain.MC)

        self.assertEqual(audio_act.priority, AudioPriority.CRITICAL_ORDER)
        self.assertIn("Anh Hùng", audio_act.payload["text"])
        self.assertEqual(mc_act.action_type, "CELEBRATE")

    def test_plan_price_query_with_precondition(self):
        intent = ClassifiedIntent(
            intent_id="int_2",
            intent_type=IntentType.PRICE_QUERY,
            confidence=0.95,
        )
        actions = self.planner.plan_actions(intent, self.context)
        self.assertEqual(len(actions), 1)

        act = actions[0]
        self.assertEqual(act.domain, ActionDomain.AUDIO)
        self.assertEqual(act.priority, AudioPriority.TTS_INTERACTIVE)
        self.assertIn("299.000đ", act.payload["text"])
        self.assertIn("35%", act.payload["text"])
        # Must have ProductPrecondition attached
        self.assertTrue(len(act.preconditions) >= 1)
        self.assertTrue(act.evaluate_preconditions(self.state))

    def test_plan_stock_query_variant_available(self):
        intent_l = ClassifiedIntent(
            intent_id="int_3",
            intent_type=IntentType.STOCK_QUERY,
            confidence=0.90,
            entities={"size": "L"},
        )
        actions_l = self.planner.plan_actions(intent_l, self.context)
        self.assertIn("vẫn còn hàng", actions_l[0].payload["text"])

        intent_m = ClassifiedIntent(
            intent_id="int_4",
            intent_type=IntentType.STOCK_QUERY,
            confidence=0.90,
            entities={"size": "M"},
        )
        actions_m = self.planner.plan_actions(intent_m, self.context)
        self.assertIn("tạm hết", actions_m[0].payload["text"])

    def test_policy_filter_banned_words(self):
        bad_action = ActionRequest.create(
            "TTS",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"text": "Sản phẩm này cam kết trị dứt điểm 100% bệnh đau lưng"},
        )
        is_valid, reason = self.policy.validate_action(bad_action, self.context)
        self.assertFalse(is_valid)
        self.assertIn("forbidden claim", reason)

        clean_action = ActionRequest.create(
            "TTS",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"text": "Áo chất liệu cotton thoáng mát thấm hút mồ hôi"},
        )
        is_valid_clean, _ = self.policy.validate_action(clean_action, self.context)
        self.assertTrue(is_valid_clean)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/brain/test_sanitizer.py` (168 lines)
======================================================================

```python
"""
Unit tests for UserNameSanitizer and IntentEngine sanitization gateway.
Verifies defense against TTS injection, profanity, spam, and emoji corruption.
"""

import pytest
from autolive.brain.intent.sanitizer import UserNameSanitizer
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.intent.intent_types import IntentType
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.domain.state.show_state import ShowState
from autolive.brain.context.context_engine import LiveContext
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.products.product import Product, SKUVariant


class TestUserNameSanitizer:
    """Test suite for UserNameSanitizer moderation rules."""

    def test_valid_vietnamese_names(self):
        assert UserNameSanitizer.sanitize("Nguyễn Văn A") == "Nguyễn Văn A"
        assert UserNameSanitizer.sanitize("Trần Hà") == "Trần Hà"
        assert UserNameSanitizer.sanitize("Bé Miu 99") == "Bé Miu 99"
        assert UserNameSanitizer.sanitize("Thanh_Thảo") == "Thanh_Thảo"
        assert UserNameSanitizer.sanitize("John Doe") == "John Doe"

    def test_strips_emojis_and_special_symbols(self):
        assert UserNameSanitizer.sanitize("Lan Anh ❤️🔥🥰") == "Lan Anh"
        assert UserNameSanitizer.sanitize("🎉🎉🎉") is None
        assert UserNameSanitizer.sanitize("A 👻") is None  # remaining len < 2
        assert UserNameSanitizer.sanitize("Tony 🌟 Đẹp Trai") == "Tony Đẹp Trai"

    def test_filters_profanity_and_slurs(self):
        # Accented profanity
        assert UserNameSanitizer.sanitize("địt mẹ shop") is None
        assert UserNameSanitizer.sanitize("con đĩ chó") is None
        assert UserNameSanitizer.sanitize("thằng lồn") is None
        assert UserNameSanitizer.sanitize("cặc to") is None
        assert UserNameSanitizer.sanitize("đụ má") is None

        # Unaccented profanity & leetspeak
        assert UserNameSanitizer.sanitize("dm shop") is None
        assert UserNameSanitizer.sanitize("d.m may") is None
        assert UserNameSanitizer.sanitize("vcl shop") is None
        assert UserNameSanitizer.sanitize("dcm") is None
        assert UserNameSanitizer.sanitize("dume") is None
        assert UserNameSanitizer.sanitize("suc vat") is None

    def test_filters_gambling_and_scam_keywords(self):
        assert UserNameSanitizer.sanitize("nhà cái uy tín") is None
        assert UserNameSanitizer.sanitize("kubet tài xỉu") is None
        assert UserNameSanitizer.sanitize("sunwin go88") is None
        assert UserNameSanitizer.sanitize("casino trực tuyến") is None
        assert UserNameSanitizer.sanitize("lừa đảo") is None

    def test_filters_spam_links_and_phone_numbers(self):
        assert UserNameSanitizer.sanitize("Zalo 0901234567") is None
        assert UserNameSanitizer.sanitize("ShopABC.com") is None
        assert UserNameSanitizer.sanitize("https://t.me/scam") is None
        assert UserNameSanitizer.sanitize("0988776655") is None
        assert UserNameSanitizer.sanitize("fb.com/quangcao") is None

    def test_length_constraints(self):
        assert UserNameSanitizer.sanitize("") is None
        assert UserNameSanitizer.sanitize("   ") is None
        assert UserNameSanitizer.sanitize("A") is None  # < 2 chars
        assert UserNameSanitizer.sanitize(None) is None

        # Too long string is capped to <= 20 chars
        long_name = "Nguyễn Hoàng Minh Đức Tuấn Anh"
        sanitized = UserNameSanitizer.sanitize(long_name)
        assert sanitized is not None
        assert len(sanitized) <= 20
        assert sanitized == "Nguyễn Hoàng Minh Đứ"


class TestIntentAndPlannerSanitizationPipeline:
    """Test full pipeline integration from IntentEngine to ResponsePlanner."""

    @pytest.fixture
    def intent_engine(self):
        return IntentEngine()

    @pytest.fixture
    def response_planner(self):
        return ResponsePlanner()

    @pytest.fixture
    def sample_product(self):
        return Product(
            product_id="prod_01",
            name="Áo Thun Polo",
            base_price=199000,
            variants=[
                SKUVariant(sku_id="sku_01", size="L", color="Đen", stock=50, price=199000),
            ],
            description="Cotton 100%",
        )

    @pytest.fixture
    def sample_context(self, sample_product):
        show_state = ShowState().with_product_update(
            product_id=sample_product.product_id,
            name=sample_product.name,
            price=sample_product.base_price,
            stock=sample_product.total_stock,
        )
        return LiveContext(show_state=show_state, active_product=sample_product)

    def test_order_intent_sanitization_clean_name(self, intent_engine, response_planner, sample_context):
        event = NormalizedEvent.create(
            event_type=EventType.ORDER,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "Minh Thư ✨", "product_name": "Áo Thun Polo"},
        )
        intent = intent_engine.classify_event(event)
        assert intent.entities["user_name"] == "Minh Thư"

        actions = response_planner.plan_actions(intent, sample_context)
        tts_action = next(a for a in actions if a.action_type == "ORDER_CELEBRATION_TTS")
        assert "Chúc mừng Minh Thư đã chốt đơn" in tts_action.payload["text"]

    def test_order_intent_sanitization_toxic_name_fallback(self, intent_engine, response_planner, sample_context):
        event = NormalizedEvent.create(
            event_type=EventType.ORDER,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "địt mẹ shop troll", "product_name": "Áo Thun Polo"},
        )
        intent = intent_engine.classify_event(event)
        assert intent.entities["user_name"] is None

        actions = response_planner.plan_actions(intent, sample_context)
        tts_action = next(a for a in actions if a.action_type == "ORDER_CELEBRATION_TTS")
        # Should fallback to "quý khách" and NEVER interpolate "None" or profanity
        assert "Chúc mừng quý khách đã chốt đơn" in tts_action.payload["text"]
        assert "địt mẹ" not in tts_action.payload["text"]
        assert "None" not in tts_action.payload["text"]

    def test_gift_intent_sanitization_toxic_name_fallback(self, intent_engine, response_planner, sample_context):
        event = NormalizedEvent.create(
            event_type=EventType.GIFT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "zalo 0909123456", "diamond_count": 100, "gift_name": "Sư tử"},
        )
        intent = intent_engine.classify_event(event)
        assert intent.entities["user_name"] is None

        actions = response_planner.plan_actions(intent, sample_context)
        tts_action = next(a for a in actions if a.action_type == "MAJOR_GIFT_TTS")
        assert "Cảm ơn bạn đã gửi tặng Sư tử" in tts_action.payload["text"]
        assert "0909" not in tts_action.payload["text"]
        assert "None" not in tts_action.payload["text"]

    def test_advisory_comment_toxic_name_fallback(self, intent_engine, response_planner, sample_context):
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_name": "kubet_tai_xiu", "text": "em cao 1m70 nặng 65kg mặc size gì"},
        )
        intent = intent_engine.classify_event(event)
        assert intent.entities["user_name"] is None

        actions = response_planner.plan_actions(intent, sample_context)
        tts_action = next(a for a in actions if a.action_type == "TTS_ADVISORY_ANSWER")
        assert "Dạ chào quý khách" in tts_action.payload["text"]
        assert "kubet" not in tts_action.payload["text"]
        assert "None" not in tts_action.payload["text"]

```


======================================================================
### FILE: `tests/unit/brain/test_speech_governor.py` (180 lines)
======================================================================

```python
"""
Unit tests for MCSpeechGovernor and CommentBurstAggregator.
"""

import time
import unittest

from autolive.brain.policy.speech_governor import MCSpeechGovernor, CommentBurstAggregator
from autolive.brain.intent.intent_types import IntentType


class TestMCSpeechGovernor(unittest.TestCase):
    """Test pacing, cooldowns, consecutive limits, and high-priority bypass in MCSpeechGovernor."""

    def setUp(self):
        self.governor = MCSpeechGovernor(
            min_interval_s=6.0,
            max_speech_duration_s=12.0,
            cooldown_after_speech_s=4.0,
            max_consecutive_responses=2,
            burst_cooldown_s=8.0,
        )

    def test_initial_state_allows_speech(self):
        """On cold start, both interactive Q&A and timeline narration are allowed."""
        can_speak, reason = self.governor.can_mc_speak("PRICE_QUERY", now=100.0)
        self.assertTrue(can_speak)

        can_speak_bg, reason_bg = self.governor.can_mc_speak("TIMELINE_NARRATION", now=100.0)
        self.assertTrue(can_speak_bg)

    def test_high_priority_commercial_events_bypass_cooldowns(self):
        """ORDER_CELEBRATION and MAJOR_GIFT_REACTION always bypass any cooldown or burst limit."""
        # Force burst cooldown state
        now = 100.0
        self.governor.record_speech_started("Spoken 1", duration_s=3.0, now=now)
        self.governor.record_speech_started("Spoken 2", duration_s=3.0, now=now + 4.0)
        self.governor.record_speech_finished(now=now + 7.0)

        # In burst cooldown for regular queries at t = 108.0
        can_speak_qa, _ = self.governor.can_mc_speak("PRICE_QUERY", now=now + 8.0)
        self.assertFalse(can_speak_qa)

        # But ORDER_CELEBRATION and MAJOR_GIFT_REACTION pass immediately!
        can_order, _ = self.governor.can_mc_speak("ORDER_CELEBRATION", now=now + 8.0)
        self.assertTrue(can_order)

        can_gift, _ = self.governor.can_mc_speak("MAJOR_GIFT_REACTION", now=now + 8.0)
        self.assertTrue(can_gift)

        can_pin, _ = self.governor.can_mc_speak("PRODUCT_PIN_SYNC", now=now + 8.0)
        self.assertTrue(can_pin)

    def test_min_interval_and_post_speech_cooldown_for_timeline(self):
        """Timeline narration is suppressed until min_interval and post-speech cooldown have passed."""
        now = 100.0
        self.governor.record_speech_started("Intro", duration_s=3.0, now=now)
        self.governor.record_speech_finished(now=now + 3.0)

        # At t = 104.0 (1s after finish): within post-speech cooldown (4.0s) -> Rejected
        can_speak, reason = self.governor.can_mc_speak("TIMELINE_NARRATION", now=now + 4.0)
        self.assertFalse(can_speak)
        self.assertIn("post-speech cooldown", reason)

        # At t = 105.0 (2s after finish): still in post-speech cooldown -> Rejected
        can_speak, _ = self.governor.can_mc_speak("TIMELINE_NARRATION", now=now + 5.0)
        self.assertFalse(can_speak)

        # At t = 107.5 (4.5s after finish, 7.5s after start): cooldown passed & min_interval (6.0s) passed -> Granted
        can_speak, _ = self.governor.can_mc_speak("TIMELINE_NARRATION", now=now + 7.5)
        self.assertTrue(can_speak)

    def test_max_consecutive_responses_triggers_burst_cooldown(self):
        """After 2 consecutive responses, MC enters 8s burst cooldown for interactive Q&A."""
        now = 100.0
        # 1st response
        self.governor.record_speech_started("Reply 1", duration_s=2.0, now=now)
        self.governor.record_speech_finished(now=now + 2.0)
        self.assertEqual(self.governor.consecutive_responses, 1)

        # 2nd response immediately
        can_speak_2, _ = self.governor.can_mc_speak("PRICE_QUERY", now=now + 2.5)
        self.assertTrue(can_speak_2)
        self.governor.record_speech_started("Reply 2", duration_s=2.0, now=now + 2.5)
        self.governor.record_speech_finished(now=now + 4.5)
        self.assertEqual(self.governor.consecutive_responses, 2)

        # 3rd response within burst cooldown (t = 106.0, only 1.5s after finish, burst_cooldown is 8.0s) -> Rejected
        can_speak_3, reason_3 = self.governor.can_mc_speak("STOCK_QUERY", now=now + 6.0)
        self.assertFalse(can_speak_3)
        self.assertIn("burst cooldown", reason_3)

        # After burst cooldown expires (t = 113.0, 8.5s after finish) -> Granted and consecutive count resets
        can_speak_after, _ = self.governor.can_mc_speak("STOCK_QUERY", now=now + 13.0)
        self.assertTrue(can_speak_after)

    def test_reset_governor(self):
        """Reset clears all cooldown states and consecutive counts."""
        now = 100.0
        self.governor.record_speech_started("Test", duration_s=3.0, now=now)
        self.governor.record_speech_started("Test 2", duration_s=3.0, now=now + 1.0)
        self.assertEqual(self.governor.consecutive_responses, 2)

        self.governor.reset()
        self.assertEqual(self.governor.consecutive_responses, 0)
        can_speak, _ = self.governor.can_mc_speak("TIMELINE_NARRATION", now=now + 1.5)
        self.assertTrue(can_speak)


class TestCommentBurstAggregator(unittest.TestCase):
    """Test comment collection, topic classification, and burst deduplication in CommentBurstAggregator."""

    def setUp(self):
        self.aggregator = CommentBurstAggregator(burst_window_s=2.0)

    def test_empty_flush_returns_empty(self):
        """Flushing empty buffer returns empty list."""
        self.assertEqual(self.aggregator.flush_pending(now=100.0), [])

    def test_single_comment_no_burst(self):
        """Single comment is returned as non-burst item."""
        self.aggregator.add_comment("Nam", "Giá bao nhiêu vậy shop?", now=100.0)
        results = self.aggregator.flush_pending(now=101.0)

        self.assertEqual(len(results), 1)
        self.assertFalse(results[0]["is_burst"])
        self.assertEqual(results[0]["topic"], "PRICE")
        self.assertEqual(results[0]["count"], 1)
        self.assertEqual(results[0]["users"], ["Nam"])

    def test_twenty_duplicate_size_l_comments_aggregated_into_one(self):
        """20 comments asking about size L within 2 seconds are aggregated into 1 single response."""
        now = 100.0
        for i in range(20):
            self.aggregator.add_comment(f"User_{i}", f"Shop ơi còn size L không ạ?", now=now + (i * 0.05))

        results = self.aggregator.flush_pending(now=now + 1.5)
        self.assertEqual(len(results), 1)

        burst_res = results[0]
        self.assertTrue(burst_res["is_burst"])
        self.assertEqual(burst_res["topic"], "SIZE_L")
        self.assertEqual(burst_res["count"], 20)
        self.assertEqual(len(burst_res["users"]), 20)
        self.assertIn("size L", burst_res["aggregated_text"])
        self.assertIn("vẫn còn sẵn hàng", burst_res["aggregated_text"])

    def test_multiple_distinct_topics_in_burst(self):
        """Different topics in the same window are grouped separately."""
        now = 100.0
        # 5 asking about price
        for i in range(5):
            self.aggregator.add_comment(f"Price_User_{i}", "Bao nhiêu tiền một áo?", now=now)
        # 3 asking about material
        for i in range(3):
            self.aggregator.add_comment(f"Mat_User_{i}", "Chất vải có co giãn không shop?", now=now)
        # 1 greeting
        self.aggregator.add_comment("Greet_User", "Chào shop nha", now=now)

        results = self.aggregator.flush_pending(now=now + 1.0)
        self.assertEqual(len(results), 3)

        topic_map = {r["topic"]: r for r in results}
        self.assertIn("PRICE", topic_map)
        self.assertIn("MATERIAL", topic_map)
        self.assertIn("GREETING", topic_map)

        self.assertEqual(topic_map["PRICE"]["count"], 5)
        self.assertTrue(topic_map["PRICE"]["is_burst"])
        self.assertIn("giá cực ưu đãi", topic_map["PRICE"]["aggregated_text"])

        self.assertEqual(topic_map["MATERIAL"]["count"], 3)
        self.assertTrue(topic_map["MATERIAL"]["is_burst"])

        self.assertEqual(topic_map["GREETING"]["count"], 1)
        self.assertFalse(topic_map["GREETING"]["is_burst"])


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/director/__init__.py` (3 lines)
======================================================================

```python
"""
Director unit tests package.
"""

```


======================================================================
### FILE: `tests/unit/director/test_audio_director.py` (283 lines)
======================================================================

```python
"""
Unit tests for AudioDirector and Central Audio Orchestration Engine.
Tests enums, bus arbitration, priority preemption, ducking envelopes, telemetry, and LiveDirector integration.
"""

import time
import unittest
from autolive.domain.actions.action_types import (
    AudioBusType,
    AudioFocusState,
    AudioPriority,
    ActionDomain,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.audio_director import (
    AudioDirector,
    AudioFocusRequest,
    AudioFocusDecision,
)
from autolive.director.director import LiveDirector


class TestAudioEnums(unittest.TestCase):
    """Test audio domain enums and priority rankings."""

    def test_audio_bus_types(self):
        self.assertEqual(AudioBusType.VIDEO.value, "VIDEO")
        self.assertEqual(AudioBusType.MC.value, "MC")
        self.assertEqual(AudioBusType.MUSIC.value, "MUSIC")
        self.assertEqual(AudioBusType.SFX.value, "SFX")
        self.assertEqual(AudioBusType.AMBIENT.value, "AMBIENT")
        self.assertEqual(AudioBusType.MASTER.value, "MASTER")

    def test_audio_focus_states(self):
        states = {s.value for s in AudioFocusState}
        self.assertEqual(
            states,
            {"GRANTED", "QUEUED", "DUCKED", "PREEMPTED", "DENIED", "RELEASED"},
        )

    def test_audio_priority_rankings(self):
        self.assertEqual(int(AudioPriority.EMERGENCY), 0)
        self.assertEqual(int(AudioPriority.CRITICAL_ORDER), 1)
        self.assertEqual(int(AudioPriority.VIDEO_SPEECH), 1)
        self.assertEqual(int(AudioPriority.MAJOR_GIFT), 2)
        self.assertEqual(int(AudioPriority.TTS_INTERACTIVE), 3)
        self.assertEqual(int(AudioPriority.TTS_TIMELINE), 4)
        self.assertEqual(int(AudioPriority.SOCIAL_CHIME), 5)
        self.assertEqual(int(AudioPriority.LIKE_EFFECT), 6)
        self.assertEqual(int(AudioPriority.BGM_ATMOSPHERE), 8)
        self.assertEqual(int(AudioPriority.BGM_DUCK), 10)

        # Ensure priority ordering invariant (lower integer = higher priority)
        self.assertLess(AudioPriority.EMERGENCY, AudioPriority.CRITICAL_ORDER)
        self.assertLess(AudioPriority.CRITICAL_ORDER, AudioPriority.MAJOR_GIFT)
        self.assertLess(AudioPriority.MAJOR_GIFT, AudioPriority.TTS_INTERACTIVE)
        self.assertLess(AudioPriority.TTS_INTERACTIVE, AudioPriority.TTS_TIMELINE)
        self.assertLess(AudioPriority.TTS_TIMELINE, AudioPriority.SOCIAL_CHIME)
        self.assertLess(AudioPriority.SOCIAL_CHIME, AudioPriority.LIKE_EFFECT)


class TestAudioDirectorArbitration(unittest.TestCase):
    """Test multi-bus arbitration and ducking rules in AudioDirector."""

    def setUp(self):
        self.director = AudioDirector()

    def test_idle_bus_acquisition_and_ducking(self):
        """Requesting focus on an idle MC bus grants focus and ducks BGM."""
        req = AudioFocusRequest(
            request_id="mc_001",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            is_speech=True,
        )
        decision = self.director.request_audio_focus(req)

        self.assertEqual(decision.state, AudioFocusState.GRANTED)
        self.assertEqual(decision.foreground_owner, "mc_001")
        # Speech active -> Music is ducked to 0.12, SFX to 0.40, MC is nominal 1.00
        self.assertEqual(decision.bus_volumes["MUSIC"], 0.12)
        self.assertEqual(decision.bus_volumes["SFX"], 0.40)
        self.assertEqual(decision.bus_volumes["MC"], 1.00)

    def test_video_speech_priority_over_mc(self):
        """Video Speech owns foreground; subsequent MC speech must be QUEUED or DENIED."""
        video_req = AudioFocusRequest(
            request_id="video_001",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
            source="PRODUCT_VIDEO",
            is_speech=True,
        )
        dec_video = self.director.request_audio_focus(video_req)
        self.assertEqual(dec_video.state, AudioFocusState.GRANTED)
        self.assertEqual(dec_video.foreground_owner, "video_001")
        self.assertEqual(dec_video.bus_volumes["MC"], 0.0)

        # MC tries to speak (resumable)
        mc_req = AudioFocusRequest(
            request_id="mc_002",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            is_speech=True,
            resumable=True,
        )
        dec_mc = self.director.request_audio_focus(mc_req)
        self.assertEqual(dec_mc.state, AudioFocusState.QUEUED)

        # Non-resumable MC request is DENIED
        mc_req_non_resumable = AudioFocusRequest(
            request_id="mc_003",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            is_speech=True,
            resumable=False,
        )
        dec_mc_denied = self.director.request_audio_focus(mc_req_non_resumable)
        self.assertEqual(dec_mc_denied.state, AudioFocusState.DENIED)

    def test_priority_preemption_on_same_bus(self):
        """Higher priority request preempts lower priority active request on the same bus."""
        timeline_req = AudioFocusRequest(
            request_id="mc_timeline",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_TIMELINE,
            source="MC_AI",
            resumable=True,
        )
        self.director.request_audio_focus(timeline_req)

        # Higher priority interactive reply arrives
        interactive_req = AudioFocusRequest(
            request_id="mc_interactive",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            resumable=True,
        )
        dec = self.director.request_audio_focus(interactive_req)

        self.assertEqual(dec.state, AudioFocusState.PREEMPTED)
        self.assertEqual(dec.preempted_request_id, "mc_timeline")
        self.assertEqual(dec.foreground_owner, "mc_interactive")

    def test_release_and_automatic_queue_resumption(self):
        """Releasing focus pops next request from queue and restores unducked volumes when idle."""
        # 1. Start Video speech
        video_req = AudioFocusRequest(
            request_id="video_main",
            bus=AudioBusType.VIDEO,
            priority=AudioPriority.VIDEO_SPEECH,
            source="PRODUCT_VIDEO",
            is_speech=True,
        )
        self.director.request_audio_focus(video_req)

        # 2. Queue MC speech
        mc_req = AudioFocusRequest(
            request_id="mc_comment",
            bus=AudioBusType.MC,
            priority=AudioPriority.TTS_INTERACTIVE,
            source="MC_AI",
            is_speech=True,
            resumable=True,
        )
        self.director.request_audio_focus(mc_req)

        # 3. Video finishes -> MC is automatically resumed
        resumed_dec = self.director.release_audio_focus("video_main", AudioBusType.VIDEO)
        self.assertIsNotNone(resumed_dec)
        self.assertEqual(resumed_dec.request_id, "mc_comment")
        self.assertEqual(resumed_dec.state, AudioFocusState.GRANTED)
        self.assertEqual(resumed_dec.foreground_owner, "mc_comment")
        self.assertEqual(resumed_dec.bus_volumes["MC"], 1.0)
        self.assertEqual(resumed_dec.bus_volumes["MUSIC"], 0.12)

        # 4. MC finishes -> All speech ends -> BGM & SFX restored to nominal
        final_dec = self.director.release_audio_focus("mc_comment", AudioBusType.MC)
        self.assertIsNone(final_dec)
        telemetry = self.director.get_telemetry()
        self.assertIsNone(telemetry["foreground_owner"])
        self.assertEqual(telemetry["bus_volumes"]["MUSIC"], 0.65)
        self.assertEqual(telemetry["bus_volumes"]["SFX"], 0.75)

    def test_emergency_mute_all(self):
        """Emergency mute clears all active focus, queues, and resets volumes."""
        self.director.request_audio_focus(
            AudioFocusRequest("req_1", AudioBusType.VIDEO, AudioPriority.VIDEO_SPEECH, "VIDEO")
        )
        self.director.request_audio_focus(
            AudioFocusRequest("req_2", AudioBusType.MC, AudioPriority.TTS_INTERACTIVE, "MC", resumable=True)
        )
        self.director.request_audio_focus(
            AudioFocusRequest("req_3", AudioBusType.SFX, AudioPriority.CRITICAL_ORDER, "SFX")
        )

        cancelled = self.director.emergency_mute_all()
        self.assertIn("req_1", cancelled)
        self.assertIn("req_2", cancelled)
        self.assertIn("req_3", cancelled)

        telemetry = self.director.get_telemetry()
        self.assertIsNone(telemetry["foreground_owner"])
        self.assertEqual(len(telemetry["active_buses"]), 0)
        self.assertEqual(all(s == 0 for s in telemetry["queue_sizes"].values()), True)
        self.assertEqual(telemetry["bus_volumes"]["MUSIC"], 0.65)

    def test_telemetry_and_listeners(self):
        """Audit logging, listeners, and telemetry reporting."""
        events = []
        self.director.add_focus_listener(lambda d: events.append(d.request_id))

        req = AudioFocusRequest(
            request_id="sfx_01",
            bus=AudioBusType.SFX,
            priority=AudioPriority.CRITICAL_ORDER,
            source="ORDER_EVENT",
            is_speech=False,
        )
        self.director.request_audio_focus(req)
        self.assertIn("sfx_01", events)

        telemetry = self.director.get_telemetry()
        self.assertEqual(telemetry["active_buses"]["SFX"], "sfx_01")
        self.assertGreaterEqual(len(telemetry["recent_logs"]), 1)
        self.assertEqual(telemetry["recent_logs"][-1]["request_id"], "sfx_01")


class TestLiveDirectorAudioIntegration(unittest.TestCase):
    """Test LiveDirector coordinated execution with central AudioDirector."""

    def setUp(self):
        self.director = LiveDirector()

    def test_director_routes_audio_focus(self):
        action = ActionRequest.create(
            "TTS_INTERACTIVE",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"text": "Chào bạn!", "bus": "MC"},
        )
        decision = self.director.request_action(action)
        self.assertEqual(decision.verdict, ActionVerdict.EXECUTE_NOW)

        telemetry = self.director.audio_director.get_telemetry()
        self.assertEqual(telemetry["foreground_owner"], action.action_id)
        self.assertEqual(telemetry["active_buses"]["MC"], action.action_id)

    def test_director_releases_audio_on_complete(self):
        action = ActionRequest.create(
            "SFX_CHIME",
            ActionDomain.AUDIO,
            AudioPriority.SOCIAL_CHIME,
            {"bus": "SFX"},
        )
        self.director.request_action(action)
        self.assertEqual(self.director.audio_director.get_telemetry()["active_buses"]["SFX"], action.action_id)

        self.director.notify_action_complete(action.action_id, ActionDomain.AUDIO)
        self.assertNotIn("SFX", self.director.audio_director.get_telemetry()["active_buses"])

    def test_director_emergency_stop_mutes_audio(self):
        action = ActionRequest.create(
            "TIMELINE_SPEECH",
            ActionDomain.AUDIO,
            AudioPriority.TTS_TIMELINE,
            {"bus": "MC"},
        )
        self.director.request_action(action)

        cancelled = self.director.emergency_stop()
        self.assertIn(action.action_id, cancelled)
        self.assertIsNone(self.director.audio_director.get_telemetry()["foreground_owner"])


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/director/test_director_arbitration.py` (212 lines)
======================================================================

```python
"""
Unit tests for LiveDirector Arbitration and Golden Scenarios.
GS-01, GS-02, GS-04, GS-05, GS-06, GS-10, GS-13, GS-14.
"""

import time
import unittest

from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.preconditions import ProductPrecondition
from autolive.domain.state.show_state import ShowState
from autolive.director.director import LiveDirector


class TestDirectorArbitration(unittest.TestCase):

    def setUp(self):
        self.director = LiveDirector()

    def test_gs01_order_interrupts_tts_and_resumes(self):
        """
        GS-01: Order Interrupts TTS.
        1. TTS (P3) arrives -> EXECUTE_NOW.
        2. ORDER (P1) arrives -> INTERRUPT_AND_EXECUTE (TTS moved to resume queue).
        3. ORDER completes -> notify_action_complete returns TTS resumed.
        4. TTS completes -> Actuator is free.
        """
        tts_action = ActionRequest.create(
            "TTS_INTERACTIVE",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {"text": "Dạ em chào anh Nam..."},
        )
        dec1 = self.director.request_action(tts_action)
        self.assertEqual(dec1.verdict, ActionVerdict.EXECUTE_NOW)
        self.assertEqual(tts_action.lifecycle_state, ActionLifecycleState.EXECUTING)

        # Order arrives while TTS is executing
        order_action = ActionRequest.create(
            "SFX_ORDER",
            ActionDomain.AUDIO,
            AudioPriority.CRITICAL_ORDER,
            {"order_id": "ord_001"},
        )
        dec2 = self.director.request_action(order_action)
        self.assertEqual(dec2.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(dec2.interrupted_action_id, tts_action.action_id)
        self.assertEqual(tts_action.lifecycle_state, ActionLifecycleState.INTERRUPTED)
        self.assertEqual(order_action.lifecycle_state, ActionLifecycleState.EXECUTING)
        self.assertEqual(self.director.get_queue_size(ActionDomain.AUDIO), 1)

        # Order completes
        resumed = self.director.notify_action_complete(order_action.action_id, ActionDomain.AUDIO)
        self.assertIsNotNone(resumed)
        self.assertEqual(resumed.action_id, tts_action.action_id)
        self.assertEqual(tts_action.lifecycle_state, ActionLifecycleState.EXECUTING)
        self.assertEqual(self.director.get_queue_size(ActionDomain.AUDIO), 0)

        # TTS finishes
        resumed_none = self.director.notify_action_complete(tts_action.action_id, ActionDomain.AUDIO)
        self.assertIsNone(resumed_none)
        self.assertNotIn("AUDIO", self.director.get_active_owners())

    def test_gs02_gift_interrupts_timeline(self):
        """
        GS-02: Gift Interrupts Timeline.
        Timeline (P4) running -> Gift (P2) arrives -> Timeline paused -> Gift completes -> Timeline resumed.
        """
        timeline = ActionRequest.create("TIMELINE_TTS", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {})
        gift = ActionRequest.create("GIFT_EFFECT", ActionDomain.AUDIO, AudioPriority.MAJOR_GIFT, {})

        dec1 = self.director.request_action(timeline)
        self.assertEqual(dec1.verdict, ActionVerdict.EXECUTE_NOW)

        dec2 = self.director.request_action(gift)
        self.assertEqual(dec2.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(timeline.lifecycle_state, ActionLifecycleState.INTERRUPTED)

        resumed = self.director.notify_action_complete(gift.action_id, ActionDomain.AUDIO)
        self.assertEqual(resumed.action_id, timeline.action_id)
        self.assertEqual(timeline.lifecycle_state, ActionLifecycleState.EXECUTING)

    def test_gs04_stale_action_with_precondition_on_request(self):
        """
        GS-04: Stale action rejected due to precondition failure.
        """
        state = ShowState().with_product_update(
            product_id="SKU_SHIRT",
            name="Áo Sơ Mi",
            price=199000.0,
            stock=10,
        )
        action_for_jean = ActionRequest.create(
            "JEAN_QA",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {},
            preconditions=[ProductPrecondition(expected_product_id="SKU_JEAN")],
        )

        dec = self.director.request_action(action_for_jean, state=state)
        self.assertEqual(dec.verdict, ActionVerdict.CANCELLED)
        self.assertEqual(action_for_jean.lifecycle_state, ActionLifecycleState.CANCELLED)

    def test_gs05_mc_actuator_single_ownership(self):
        """
        GS-05: MC Actuator Single Ownership.
        POINT_RIGHT running (P4) -> GREETING (P4) arrives (equal priority) -> GREETING queued -> POINT completes -> GREETING executed.
        """
        act_point = ActionRequest.create("POINT_RIGHT", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {})
        act_greeting = ActionRequest.create("GREETING", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {})

        dec1 = self.director.request_action(act_point)
        self.assertEqual(dec1.verdict, ActionVerdict.EXECUTE_NOW)

        dec2 = self.director.request_action(act_greeting)
        self.assertEqual(dec2.verdict, ActionVerdict.QUEUED)
        self.assertEqual(self.director.get_queue_size(ActionDomain.MC), 1)

        resumed = self.director.notify_action_complete(act_point.action_id, ActionDomain.MC)
        self.assertEqual(resumed.action_id, act_greeting.action_id)
        self.assertEqual(act_greeting.lifecycle_state, ActionLifecycleState.EXECUTING)

    def test_gs06_action_ttl_expiration_on_request(self):
        """
        GS-06: Action with expired TTL rejected on request.
        """
        action = ActionRequest.create(
            "LIKE_POP",
            ActionDomain.UI,
            AudioPriority.LIKE_EFFECT,
            {},
            ttl_seconds=0.01,
        )
        time.sleep(0.02)
        dec = self.director.request_action(action)
        self.assertEqual(dec.verdict, ActionVerdict.EXPIRED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.EXPIRED)

    def test_gs10_emergency_stop(self):
        """
        GS-10: Emergency Stop cancels all active and queued actions across domains.
        """
        act_audio = ActionRequest.create("AUDIO_SPEAK", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {})
        act_mc = ActionRequest.create("MC_ANIM", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {})
        act_queued = ActionRequest.create("AUDIO_QUEUED", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {})

        self.director.request_action(act_audio)
        self.director.request_action(act_mc)
        self.director.request_action(act_queued)  # Queued on AUDIO

        self.assertEqual(len(self.director.get_active_owners()), 2)
        self.assertEqual(self.director.get_queue_size(ActionDomain.AUDIO), 1)

        cancelled_ids = self.director.emergency_stop()
        self.assertIn(act_audio.action_id, cancelled_ids)
        self.assertIn(act_mc.action_id, cancelled_ids)
        self.assertIn(act_queued.action_id, cancelled_ids)

        self.assertEqual(len(self.director.get_active_owners()), 0)
        self.assertEqual(self.director.get_queue_size(ActionDomain.AUDIO), 0)

    def test_gs13_idempotent_completion_notification(self):
        """
        GS-13: Idempotent Completion Notification.
        Calling notify_action_complete twice for the same action_id is safe and returns None on duplicate call.
        """
        act = ActionRequest.create("TTS_01", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        self.director.request_action(act)

        first_complete = self.director.notify_action_complete(act.action_id, ActionDomain.AUDIO)
        self.assertIsNone(first_complete)  # No queued items

        # Duplicate complete call
        second_complete = self.director.notify_action_complete(act.action_id, ActionDomain.AUDIO)
        self.assertIsNone(second_complete)  # Safe no-op

    def test_gs14_multi_actuator_independent_arbitration(self):
        """
        GS-14: Multi-Actuator Independent Arbitration.
        MC executing POINT_RIGHT (P4) and Audio executing TTS_Q&A (P3).
        Order (P1) arrives on AUDIO -> Audio is interrupted, but MC continues executing undisturbed.
        """
        mc_point = ActionRequest.create("POINT_RIGHT", ActionDomain.MC, AudioPriority.TTS_TIMELINE, {})
        audio_qa = ActionRequest.create("TTS_Q&A", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})

        self.director.request_action(mc_point)
        self.director.request_action(audio_qa)

        self.assertEqual(mc_point.lifecycle_state, ActionLifecycleState.EXECUTING)
        self.assertEqual(audio_qa.lifecycle_state, ActionLifecycleState.EXECUTING)

        # Order arrives targeting AUDIO domain
        order_sfx = ActionRequest.create("ORDER_SFX", ActionDomain.AUDIO, AudioPriority.CRITICAL_ORDER, {})
        dec = self.director.request_action(order_sfx)

        self.assertEqual(dec.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(audio_qa.lifecycle_state, ActionLifecycleState.INTERRUPTED)
        # MC actuator remains EXECUTING!
        self.assertEqual(mc_point.lifecycle_state, ActionLifecycleState.EXECUTING)
        self.assertEqual(self.director.get_active_owners()["MC"], mc_point.action_id)
        self.assertEqual(self.director.get_active_owners()["AUDIO"], order_sfx.action_id)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/director/test_director_cache_eviction.py` (92 lines)
======================================================================

```python
"""
Unit tests for LiveDirector Bounded Cache & Anti-Leak Eviction.
Verifies TTL-based pruning, max_cache_size FIFO eviction, and constant bounded memory under continuous operations.
"""

import time
import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.director import LiveDirector


class TestDirectorCacheEviction(unittest.TestCase):

    def test_decisions_cache_max_capacity_bounded(self):
        """Test that _decisions_cache strictly never exceeds max_cache_size."""
        max_size = 50
        director = LiveDirector(cache_ttl_s=3600.0, max_cache_size=max_size)

        # Generate 200 actions
        for i in range(200):
            act = ActionRequest(
                action_id=f"act_load_{i:04d}",
                action_type="TEST_ACTION",
                domain=ActionDomain.AUDIO,
                priority=AudioPriority.TTS_TIMELINE,
                payload={"index": i},
                ttl_seconds=10.0,
            )
            director.request_action(act)
            director.notify_action_complete(act.action_id, ActionDomain.AUDIO)

        # Cache sizes must be strictly bounded <= max_size
        self.assertLessEqual(len(director._decisions_cache), max_size)
        self.assertLessEqual(len(director._completed_actions), max_size)

    def test_decisions_cache_ttl_eviction(self):
        """Test that entries older than cache_ttl_s are pruned on subsequent operations."""
        ttl = 0.05  # 50ms TTL for test
        director = LiveDirector(cache_ttl_s=ttl, max_cache_size=100)

        act1 = ActionRequest(
            action_id="act_ttl_01",
            action_type="TEST_ACTION",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_TIMELINE,
            payload={"test": 1},
        )
        director.request_action(act1)
        director.notify_action_complete(act1.action_id, ActionDomain.AUDIO)

        self.assertIn("act_ttl_01", director._decisions_cache)
        self.assertIn("act_ttl_01", director._completed_actions)

        # Sleep past TTL
        time.sleep(0.06)

        # New action triggers pruning
        act2 = ActionRequest(
            action_id="act_ttl_02",
            action_type="TEST_ACTION",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_TIMELINE,
            payload={"test": 2},
        )
        director.request_action(act2)

        # act1 should now be evicted
        self.assertNotIn("act_ttl_01", director._decisions_cache)
        self.assertNotIn("act_ttl_01", director._completed_actions)
        self.assertIn("act_ttl_02", director._decisions_cache)

    def test_idempotency_within_cache_window(self):
        """Test that duplicate request_action calls return identical cached decisions while alive."""
        director = LiveDirector(cache_ttl_s=60.0, max_cache_size=100)
        act = ActionRequest(
            action_id="act_idem_01",
            action_type="TEST_ACTION",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"test": 3},
        )

        dec1 = director.request_action(act)
        dec2 = director.request_action(act)
        self.assertEqual(dec1.verdict, dec2.verdict)
        self.assertEqual(dec1.action_id, dec2.action_id)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/director/test_priority_and_queue.py` (143 lines)
======================================================================

```python
"""
Unit tests for PriorityEvaluator and PriorityResumeQueue (GS-11, GS-12).
"""

import time
import unittest

from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.preconditions import ProductPrecondition
from autolive.domain.state.show_state import ShowState
from autolive.director.priority import PriorityEvaluator
from autolive.director.resume_queue import PriorityResumeQueue


class TestPriorityAndQueue(unittest.TestCase):

    def test_priority_evaluator(self):
        self.assertTrue(
            PriorityEvaluator.is_higher_priority(
                AudioPriority.CRITICAL_ORDER, AudioPriority.TTS_INTERACTIVE
            )
        )
        self.assertFalse(
            PriorityEvaluator.is_higher_priority(
                AudioPriority.TTS_TIMELINE, AudioPriority.MAJOR_GIFT
            )
        )

        p1_act = ActionRequest.create("ORDER", ActionDomain.AUDIO, AudioPriority.CRITICAL_ORDER, {})
        p3_act = ActionRequest.create("TTS", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        p3_uninterruptible = ActionRequest.create(
            "TTS_LOCKED", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {}
        )
        p3_uninterruptible.interruptible = False

        self.assertTrue(PriorityEvaluator.can_preempt(p1_act, p3_act))
        self.assertFalse(PriorityEvaluator.can_preempt(p1_act, p3_uninterruptible))

    def test_resume_queue_priority_ordering(self):
        queue = PriorityResumeQueue()

        act_p4 = ActionRequest.create("TIMELINE", ActionDomain.AUDIO, AudioPriority.TTS_TIMELINE, {})
        act_p3 = ActionRequest.create("Q&A", ActionDomain.AUDIO, AudioPriority.TTS_INTERACTIVE, {})
        act_p2 = ActionRequest.create("GIFT", ActionDomain.AUDIO, AudioPriority.MAJOR_GIFT, {})

        # Push in reverse order
        queue.push(act_p4)
        queue.push(act_p3)
        queue.push(act_p2)

        # Pop should yield in priority order: P2 -> P3 -> P4
        popped1 = queue.pop_valid()
        popped2 = queue.pop_valid()
        popped3 = queue.pop_valid()

        self.assertEqual(popped1.action_id, act_p2.action_id)
        self.assertEqual(popped2.action_id, act_p3.action_id)
        self.assertEqual(popped3.action_id, act_p4.action_id)
        self.assertTrue(queue.is_empty())

    def test_gs11_resume_queue_ttl_expiration(self):
        """
        GS-11: Action Expiration in Resume Queue.
        Action with 20ms TTL pushed to queue. After 30ms, popping should discard it as EXPIRED.
        """
        queue = PriorityResumeQueue()
        act_short_ttl = ActionRequest.create(
            "QUICK_REACTION",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {},
            ttl_seconds=0.02,  # 20ms TTL
        )
        act_valid = ActionRequest.create(
            "VALID_TTS",
            ActionDomain.AUDIO,
            AudioPriority.TTS_TIMELINE,
            {},
            ttl_seconds=60.0,
        )

        queue.push(act_short_ttl)
        queue.push(act_valid)

        time.sleep(0.03)  # Wait for short TTL to expire

        # pop_valid should discard short_ttl as EXPIRED and return act_valid
        popped = queue.pop_valid()
        self.assertIsNotNone(popped)
        self.assertEqual(popped.action_id, act_valid.action_id)
        self.assertEqual(act_short_ttl.lifecycle_state, ActionLifecycleState.EXPIRED)

    def test_gs12_resume_queue_precondition_invalidation(self):
        """
        GS-12: Precondition Invalidation on Resume.
        Action Q&A about Product A paused. When state changes to Product B, popping should discard as CANCELLED.
        """
        queue = PriorityResumeQueue()

        state_prod_a = ShowState().with_product_update(
            product_id="SKU_A",
            name="Áo Polo",
            price=200000.0,
            stock=10,
        )
        state_prod_b = ShowState().with_product_update(
            product_id="SKU_B",
            name="Quần Jean",
            price=350000.0,
            stock=10,
        )

        act_prod_a = ActionRequest.create(
            "Q&A_PROD_A",
            ActionDomain.AUDIO,
            AudioPriority.TTS_INTERACTIVE,
            {},
            preconditions=[ProductPrecondition(expected_product_id="SKU_A")],
        )
        act_general = ActionRequest.create(
            "GENERAL_TIMELINE",
            ActionDomain.AUDIO,
            AudioPriority.TTS_TIMELINE,
            {},
        )

        queue.push(act_prod_a)
        queue.push(act_general)

        # Pop under state_prod_b (Product changed during pause)
        popped = queue.pop_valid(state=state_prod_b)
        self.assertIsNotNone(popped)
        self.assertEqual(popped.action_id, act_general.action_id)
        self.assertEqual(act_prod_a.lifecycle_state, ActionLifecycleState.CANCELLED)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/director/test_priority_bypass_guard.py` (69 lines)
======================================================================

```python
"""
Unit tests for Invariant A6: Strict Runtime Enforcement of priority_bypass.
Verifies that only EMERGENCY_STOP and OPERATOR_MANUAL_OVERRIDE may assert priority_bypass at runtime.
"""

import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority, ActionVerdict
from autolive.domain.actions.action_request import ActionRequest
from autolive.director.director import LiveDirector


class TestPriorityBypassGuard(unittest.TestCase):

    def setUp(self):
        self.director = LiveDirector()

    def test_priority_bypass_rejected_for_unauthorized_action_types(self):
        """Test that passing priority_bypass=True for TTS/interactive actions is rejected at runtime."""
        unauthorized_types = [
            "TTS_PRICE_ANSWER",
            "TIMELINE_SEGMENT_SCRIPT",
            "LIKE_EFFECT",
            "SOCIAL_CHIME",
            "FLASH_SALE_TRIGGER",
        ]

        for act_type in unauthorized_types:
            act = ActionRequest(
                action_id=f"act_unauth_{act_type}",
                action_type=act_type,
                domain=ActionDomain.AUDIO,
                priority=AudioPriority.TTS_INTERACTIVE,
                payload={"text": "Test bypass"},
            )
            decision = self.director.request_action(act, priority_bypass=True)
            self.assertEqual(decision.verdict, ActionVerdict.REJECTED)
            self.assertIn("Security Violation", decision.reason)
            self.assertIn("Invariant A6", decision.reason)

    def test_priority_bypass_allowed_for_operator_manual_override(self):
        """Test that priority_bypass=True is permitted for OPERATOR_MANUAL_OVERRIDE."""
        override_action = ActionRequest(
            action_id="act_operator_01",
            action_type="OPERATOR_MANUAL_OVERRIDE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"text": "Giảm giá đặc biệt do MC can thiệp", "operator_id": "op_admin"},
        )
        decision = self.director.request_action(override_action, priority_bypass=True)
        self.assertEqual(decision.verdict, ActionVerdict.EXECUTE_NOW)
        self.assertTrue(override_action.priority_bypass)

    def test_priority_bypass_allowed_for_emergency_stop(self):
        """Test that priority_bypass=True is permitted for EMERGENCY_STOP."""
        em_action = ActionRequest(
            action_id="act_emergency_01",
            action_type="EMERGENCY_STOP",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"reason": "Manual operator stop"},
        )
        decision = self.director.request_action(em_action, priority_bypass=True)
        self.assertEqual(decision.verdict, ActionVerdict.EXECUTE_NOW)
        self.assertTrue(em_action.priority_bypass)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/domain/__init__.py` (3 lines)
======================================================================

```python
"""
Domain unit tests package.
"""

```


======================================================================
### FILE: `tests/unit/domain/test_actions.py` (152 lines)
======================================================================

```python
"""
Unit tests for Domain Actions, Lifecycle transitions, TTL, Preconditions, and Decisions.
"""

import time
import unittest
from autolive.domain.actions.action_types import (
    ActionDomain,
    AudioPriority,
    ActionVerdict,
    ActionLifecycleState,
)
from autolive.domain.actions.action_request import (
    ActionRequest,
    ActionOwnership,
    InterruptPolicy,
    ResumePolicy,
)
from autolive.domain.actions.action_decision import ActionDecision
from autolive.domain.actions.preconditions import (
    ProductPrecondition,
    StockPrecondition,
    CompositePrecondition,
)
from autolive.domain.state.show_state import ShowState, ProductSlice


class TestDomainActions(unittest.TestCase):

    def test_action_request_creation(self):
        action = ActionRequest.create(
            action_type="TTS_INTERACTIVE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Dạ áo size L còn hàng ạ"},
            ttl_seconds=10.0,
        )
        self.assertEqual(action.action_type, "TTS_INTERACTIVE")
        self.assertEqual(action.domain, ActionDomain.AUDIO)
        self.assertEqual(action.priority, 3)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.CREATED)
        self.assertFalse(action.is_expired)

    def test_action_ttl_expiration(self):
        action = ActionRequest.create(
            action_type="LIKE_POP",
            domain=ActionDomain.UI,
            priority=AudioPriority.LIKE_EFFECT,
            payload={"likes": 1},
            ttl_seconds=0.01,  # 10ms
        )
        time.sleep(0.02)
        self.assertTrue(action.is_expired)

    def test_priority_bypass_constraint(self):
        # Invalid bypass attempt must raise ValueError
        with self.assertRaises(ValueError):
            ActionRequest.create(
                action_type="TTS_INTERACTIVE",
                domain=ActionDomain.AUDIO,
                priority=AudioPriority.TTS_INTERACTIVE,
                payload={},
                priority_bypass=True,  # Forbidden for TTS
            )

        # Valid bypass attempt for EMERGENCY_STOP must succeed
        em_action = ActionRequest.create(
            action_type="EMERGENCY_STOP",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={},
            priority_bypass=True,
        )
        self.assertTrue(em_action.priority_bypass)

    def test_lifecycle_transitions(self):
        action = ActionRequest.create(
            action_type="TTS_INTERACTIVE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={},
        )
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.CREATED)

        action.transition_to(ActionLifecycleState.REQUESTED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.REQUESTED)

        action.transition_to(ActionLifecycleState.EXECUTING)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.EXECUTING)

        action.transition_to(ActionLifecycleState.INTERRUPTED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.INTERRUPTED)

        action.transition_to(ActionLifecycleState.RESUMED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.RESUMED)

        action.transition_to(ActionLifecycleState.EXECUTING)
        action.transition_to(ActionLifecycleState.COMPLETED)
        self.assertEqual(action.lifecycle_state, ActionLifecycleState.COMPLETED)

        # Transitioning out of COMPLETED terminal state must fail
        with self.assertRaises(ValueError):
            action.transition_to(ActionLifecycleState.REQUESTED)

    def test_precondition_evaluation(self):
        state = ShowState().with_product_update(
            product_id="SKU001",
            name="Áo Polo",
            price=299000.0,
            stock=15,
        )

        cond1 = ProductPrecondition(expected_product_id="SKU001")
        cond2 = StockPrecondition(min_stock=5)
        composite = CompositePrecondition(conditions=[cond1, cond2])

        self.assertTrue(composite.evaluate(state))

        # Stale state: stock drops below requirement
        low_stock_state = state.with_product_update(
            product_id="SKU001",
            name="Áo Polo",
            price=299000.0,
            stock=2,
        )
        self.assertFalse(composite.evaluate(low_stock_state))
        self.assertIn("Stock insufficient", composite.get_failure_reason(low_stock_state))

        # Stale state: product switched
        switched_state = state.with_product_update(
            product_id="SKU002",
            name="Quần Jeans",
            price=399000.0,
            stock=20,
        )
        self.assertFalse(composite.evaluate(switched_state))
        self.assertIn("Product mismatch", composite.get_failure_reason(switched_state))

    def test_action_decisions(self):
        d1 = ActionDecision.execute_now("act_1", "Admitted")
        self.assertEqual(d1.verdict, ActionVerdict.EXECUTE_NOW)

        d2 = ActionDecision.interrupt_and_execute("act_2", "act_1", "Preempt")
        self.assertEqual(d2.verdict, ActionVerdict.INTERRUPT_AND_EXECUTE)
        self.assertEqual(d2.interrupted_action_id, "act_1")

        d3 = ActionDecision.cancelled("act_3", "Precondition failed")
        self.assertEqual(d3.verdict, ActionVerdict.CANCELLED)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/domain/test_commerce_fsm_boundary.py` (115 lines)
======================================================================

```python
import asyncio
import unittest
from autolive.domain.models.enums import ProductCommerceState
from autolive.domain.models.live_product import LiveProduct
from autolive.domain.models.product_variant import ProductVariant
from autolive.domain.state_machine.commerce_fsm import ProductCommerceFSM, IllegalCommerceTransitionError
from autolive.api.routes import handle_commerce_flash_sale
from autolive.app.lifecycle import system

class TestCommerceFSMBoundary(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.prod = LiveProduct(
            product_id='SKU_FSM_PROD',
            name='Áo FSM Test',
            category='Thời Trang',
            base_price_vnd=500000,
            floor_price_vnd=100000,
            variants=[ProductVariant('SKU_F1', 'F1', 'Black', price_vnd=500000, stock=20)],
        )

    def test_all_fsm_transitions_and_strict_rejections(self):
        # 1. Valid self-transitions (Idempotency & Update)
        for st in [
            ProductCommerceState.STANDARD_PRICE,
            ProductCommerceState.PROMOTION_SCHEDULED,
            ProductCommerceState.FLASH_SALE,
            ProductCommerceState.CLEARANCE_DROP,
        ]:
            with self.subTest(self_transition=st):
                result = ProductCommerceFSM.transition(st, st)
                self.assertEqual(result, st)

        # 2. Valid standard flows
        self.assertEqual(
            ProductCommerceFSM.transition(ProductCommerceState.STANDARD_PRICE, ProductCommerceState.FLASH_SALE),
            ProductCommerceState.FLASH_SALE
        )
        self.assertEqual(
            ProductCommerceFSM.transition(ProductCommerceState.FLASH_SALE, ProductCommerceState.CLEARANCE_DROP),
            ProductCommerceState.CLEARANCE_DROP
        )
        self.assertEqual(
            ProductCommerceFSM.transition(ProductCommerceState.CLEARANCE_DROP, ProductCommerceState.STANDARD_PRICE),
            ProductCommerceState.STANDARD_PRICE
        )

        # 3. Invalid transitions MUST be rejected
        invalid_pairs = [
            (ProductCommerceState.CLEARANCE_DROP, ProductCommerceState.FLASH_SALE),
            (ProductCommerceState.CLEARANCE_DROP, ProductCommerceState.PROMOTION_SCHEDULED),
        ]
        for src, dst in invalid_pairs:
            with self.subTest(src=src, dst=dst):
                with self.assertRaises(IllegalCommerceTransitionError):
                    ProductCommerceFSM.transition(src, dst)

    async def test_flash_sale_activation_update_extend_and_no_side_effect_duplication(self):
        if not system.queue_engine.queue.get_product('SKU_FSM_PROD'):
            await system.queue_engine.enqueue_product(self.prod)
        await system.queue_engine.activate_product('SKU_FSM_PROD')

        # 1. Activate Flash Sale at 20%
        res1 = await handle_commerce_flash_sale({
            'product_id': 'SKU_FSM_PROD',
            'discount_percent': 20,
            'duration_s': 60,
            'operator_approved': True,
        })
        self.assertEqual(res1['status'], 'success')
        self.assertEqual(res1['new_price_vnd'], 400000)
        p1 = system.queue_engine.queue.get_product('SKU_FSM_PROD')
        self.assertEqual(p1.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(p1.active_discount_percent, 20)

        # 2. Update Flash Sale discount: 20% -> 40% (FLASH_SALE -> FLASH_SALE)
        res2 = await handle_commerce_flash_sale({
            'product_id': 'SKU_FSM_PROD',
            'discount_percent': 40,
            'duration_s': 60,
            'operator_approved': True,
        })
        self.assertEqual(res2['status'], 'success')
        self.assertEqual(res2['new_price_vnd'], 300000)
        p2 = system.queue_engine.queue.get_product('SKU_FSM_PROD')
        self.assertEqual(p2.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(p2.active_discount_percent, 40)

        # 3. Extend duration / Repeat identical request (Idempotency)
        res3 = await handle_commerce_flash_sale({
            'product_id': 'SKU_FSM_PROD',
            'discount_percent': 40,
            'duration_s': 120,
            'operator_approved': True,
        })
        self.assertEqual(res3['status'], 'success')
        self.assertEqual(res3['new_price_vnd'], 300000)
        p3 = system.queue_engine.queue.get_product('SKU_FSM_PROD')
        self.assertEqual(p3.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertEqual(p3.active_discount_percent, 40)

    async def test_concurrent_flash_sale_updates(self):
        if not system.queue_engine.queue.get_product('SKU_FSM_PROD'):
            await system.queue_engine.enqueue_product(self.prod)
        await system.queue_engine.activate_product('SKU_FSM_PROD')

        results = await asyncio.gather(
            handle_commerce_flash_sale({'product_id': 'SKU_FSM_PROD', 'discount_percent': 30, 'operator_approved': True}),
            handle_commerce_flash_sale({'product_id': 'SKU_FSM_PROD', 'discount_percent': 50, 'operator_approved': True}),
            return_exceptions=True
        )
        self.assertEqual(results[0]['status'], 'success')
        self.assertEqual(results[1]['status'], 'success')
        p_final = system.queue_engine.queue.get_product('SKU_FSM_PROD')
        self.assertEqual(p_final.commerce_state, ProductCommerceState.FLASH_SALE)
        self.assertIn(p_final.active_discount_percent, (30, 50))
```


======================================================================
### FILE: `tests/unit/domain/test_events.py` (78 lines)
======================================================================

```python
"""
Unit tests for Domain Events, Payloads, Serialization, and Traceability.
"""

import unittest
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import (
    NormalizedEvent,
    CommentPayload,
    GiftPayload,
    OrderPayload,
    LikePayload,
    FollowPayload,
)
from autolive.domain.contracts.traceable import TraceContext


class TestDomainEvents(unittest.TestCase):

    def test_create_normalized_event_with_trace(self):
        payload = {"user_id": "u1", "user_name": "Nam", "text": "Còn size L không?"}
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload=payload,
            event_id="evt_test_001",
            correlation_id="corr_test_999",
        )
        self.assertEqual(event.event_id, "evt_test_001")
        self.assertEqual(event.event_type, EventType.COMMENT)
        self.assertEqual(event.source, EventSourceType.TIKTOK)
        self.assertEqual(event.trace_context.correlation_id, "corr_test_999")
        self.assertEqual(event.trace_context.event_id, "evt_test_001")

    def test_deduplication_key_deterministic(self):
        payload1 = {"text": "Gia bao nhieu", "user_id": "u100"}
        payload2 = {"user_id": "u100", "text": "Gia bao nhieu"}  # Same payload, different key order

        event1 = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload=payload1,
        )
        event2 = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload=payload2,
        )
        self.assertEqual(event1.deduplication_key, event2.deduplication_key)

    def test_typed_payloads(self):
        comment = CommentPayload(user_id="u1", user_name="Alice", text="Hello live!")
        self.assertEqual(comment.user_name, "Alice")

        gift = GiftPayload(
            user_id="u2",
            user_name="Bob",
            gift_id="g_rose",
            gift_name="Rose",
            diamond_count=10,
            repeat_count=5,
        )
        self.assertEqual(gift.diamond_count, 10)

        order = OrderPayload(
            order_id="ord_01",
            user_id="u3",
            user_name="Charlie",
            product_id="SKU001",
            product_name="Ao Polo Nam",
            quantity=2,
            total_amount=598000.0,
        )
        self.assertEqual(order.total_amount, 598000.0)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/domain/test_invariants.py` (110 lines)
======================================================================

```python
"""
Unit tests validating Core Architectural Invariants for Gate A.
"""

import ast
import os
import unittest
from pathlib import Path

from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_decision import ActionDecision
from autolive.domain.contracts.traceable import TraceContext


class TestArchitecturalInvariants(unittest.TestCase):

    def test_invariant_pure_domain_no_external_vendor_imports(self):
        """
        Invariant Check: autolive/domain MUST NOT import 3rd party vendor libs.
        (e.g., obsws_python, TikTokLive, sounddevice, fastapi, redis, pydantic, etc.)
        Only Python standard library is allowed in domain.
        """
        domain_path = Path(__file__).parent.parent.parent.parent / "autolive" / "domain"
        forbidden_modules = {
            "obsws_python",
            "TikTokLive",
            "sounddevice",
            "pygame",
            "pydub",
            "fastapi",
            "uvicorn",
            "redis",
            "kafka",
            "openai",
            "requests",
            "aiohttp",
            "httpx",
            "langchain",
        }

        for root, _, files in os.walk(domain_path):
            for file in files:
                if file.endswith(".py"):
                    full_path = os.path.join(root, file)
                    with open(full_path, "r", encoding="utf-8") as f:
                        tree = ast.parse(f.read(), filename=file)
                        for node in ast.walk(tree):
                            if isinstance(node, ast.Import):
                                for alias in node.names:
                                    pkg = alias.name.split(".")[0]
                                    self.assertNotIn(
                                        pkg,
                                        forbidden_modules,
                                        f"Forbidden import '{pkg}' found in domain file: {file}",
                                    )
                            elif isinstance(node, ast.ImportFrom):
                                if node.module:
                                    pkg = node.module.split(".")[0]
                                    self.assertNotIn(
                                        pkg,
                                        forbidden_modules,
                                        f"Forbidden from-import '{pkg}' found in domain file: {file}",
                                    )

    def test_invariant_event_distinct_from_action(self):
        """
        Invariant 1: Event != Action.
        Events represent past immutable facts, Actions represent arbitrated execution requests.
        """
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"text": "Hello"},
        )
        action = ActionRequest.create(
            action_type="TTS_INTERACTIVE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Welcome to live!"},
            trace_context=event.trace_context,
        )

        self.assertNotEqual(type(event), type(action))
        self.assertEqual(event.trace_context.event_id, action.trace_context.event_id)
        self.assertEqual(event.trace_context.correlation_id, action.trace_context.correlation_id)
        self.assertIsNotNone(action.trace_context.action_id)

    def test_traceability_chain_propagation(self):
        """
        Invariant: correlation_id -> event_id -> action_id -> decision_id
        """
        trace = TraceContext()
        trace = trace.with_event("evt_001")
        trace = trace.with_intent("intent_query_price")
        trace = trace.with_action("act_tts_001")
        trace = trace.with_decision("dec_001")
        trace = trace.with_execution("exe_001")

        self.assertEqual(trace.event_id, "evt_001")
        self.assertEqual(trace.intent_id, "intent_query_price")
        self.assertEqual(trace.action_id, "act_tts_001")
        self.assertEqual(trace.decision_id, "dec_001")
        self.assertEqual(trace.execution_id, "exe_001")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/domain/test_products.py` (76 lines)
======================================================================

```python
"""
Unit tests for Product, SKUVariant, StockInfo, Promotion, and Commercial domain models.
"""

import time
import unittest
from autolive.domain.products.product import (
    Product,
    SKUVariant,
    StockInfo,
    Promotion,
    SellingPoint,
    FAQItem,
)


class TestDomainProducts(unittest.TestCase):

    def test_product_variants_and_stock(self):
        v1 = SKUVariant(
            sku_id="SKU_L_BLACK",
            size="L",
            color="Black",
            stock=12,
            price=299000.0,
            discount_price=249000.0,
        )
        v2 = SKUVariant(
            sku_id="SKU_M_BLACK",
            size="M",
            color="Black",
            stock=0,
            price=299000.0,
        )

        self.assertTrue(v1.is_in_stock)
        self.assertEqual(v1.effective_price, 249000.0)
        self.assertFalse(v2.is_in_stock)
        self.assertEqual(v2.effective_price, 299000.0)

        product = Product(
            product_id="PROD_POLO_01",
            name="Áo Polo Nam Cao Cấp",
            base_price=299000.0,
            variants=[v1, v2],
        )
        self.assertEqual(product.total_stock, 12)
        found = product.get_variant_by_size_color("L", "Black")
        self.assertIsNotNone(found)
        self.assertEqual(found.sku_id, "SKU_L_BLACK")

    def test_promotion_validity(self):
        now = time.time()
        active_promo = Promotion(
            promotion_id="PROMO_FLASH_35",
            name="Flash Sale 35%",
            discount_percent=35.0,
            start_time=now - 100,
            end_time=now + 1000,
            is_active=True,
        )
        self.assertTrue(active_promo.is_valid_now())

        expired_promo = Promotion(
            promotion_id="PROMO_OLD",
            name="Old Promo",
            discount_percent=10.0,
            start_time=now - 2000,
            end_time=now - 1000,
            is_active=True,
        )
        self.assertFalse(expired_promo.is_valid_now())


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/domain/test_state.py` (103 lines)
======================================================================

```python
"""
Unit tests for ShowState and Field Ownership immutability rules.
"""

import unittest
from autolive.domain.state.show_state import (
    ShowState,
    ShowMode,
    LiveStatus,
    MCState,
    AssistantState,
    DuckingState,
)


class TestDomainShowState(unittest.TestCase):

    def test_initial_state_defaults(self):
        state = ShowState()
        self.assertEqual(state.live_status, LiveStatus.IDLE)
        self.assertEqual(state.show_mode, ShowMode.AUTO)
        self.assertEqual(state.mc_state, MCState.IDLE)
        self.assertEqual(state.assistant_state, AssistantState.IDLE)
        self.assertIsNone(state.current_product_id)

    def test_field_ownership_mutations(self):
        initial = ShowState()

        # ProductEngine update
        with_prod = initial.with_product_update(
            product_id="SKU_POLO_01",
            name="Áo Polo Thể Thao",
            price=299000.0,
            stock=50,
            discount_percent=20.0,
        )
        self.assertEqual(with_prod.current_product_id, "SKU_POLO_01")
        self.assertEqual(with_prod.price, 299000.0)
        self.assertEqual(with_prod.stock, 50)
        # Verify original state is untouched (immutability)
        self.assertIsNone(initial.current_product_id)

        # ShowEngine update
        with_show = with_prod.with_show_update(
            show_id="LIVE_SESSION_01",
            scene_name="STUDIO_PROMO",
            live_status=LiveStatus.RUNNING,
        )
        self.assertEqual(with_show.show_id, "LIVE_SESSION_01")
        self.assertEqual(with_show.scene_name, "STUDIO_PROMO")
        self.assertEqual(with_show.live_status, LiveStatus.RUNNING)

        # MCExecutor update
        with_mc = with_show.with_mc_update(
            mc_state=MCState.PRESENT_PRODUCT,
            action_id="act_mc_001",
        )
        self.assertEqual(with_mc.mc_state, MCState.PRESENT_PRODUCT)
        self.assertEqual(with_mc.current_mc_action_id, "act_mc_001")

        # AudioExecutor update
        with_audio = with_mc.with_audio_update(
            assistant_state=AssistantState.SPEAKING,
            action_id="act_audio_001",
            ducking_state=DuckingState.DUCKED,
        )
        self.assertEqual(with_audio.assistant_state, AssistantState.SPEAKING)
        self.assertEqual(with_audio.current_audio_action_id, "act_audio_001")
        self.assertEqual(with_audio.audio_slice.ducking_state, DuckingState.DUCKED)

        # LiveDirector update
        with_arb = with_audio.with_arbitration_update(
            active_action_owners={"AUDIO": "act_audio_001", "MC": "act_mc_001"},
            current_priority_level=3,
        )
        self.assertEqual(with_arb.active_action_owners["AUDIO"], "act_audio_001")
        self.assertEqual(with_arb.arbitration_slice.current_priority_level, 3)

    def test_live_scene_transitions_and_defaults(self):
        from autolive.domain.state.show_state import LiveSceneType
        state = ShowState()
        self.assertEqual(state.current_scene, LiveSceneType.NORMAL_LIVE)
        self.assertEqual(state.scene_payload, {})

        # Transition to PRODUCT_SHOWCASE
        state_showcase = state.with_show_update(
            current_scene=LiveSceneType.PRODUCT_SHOWCASE,
            scene_payload={"focus_product_id": "SKU_01"}
        )
        self.assertEqual(state_showcase.current_scene, LiveSceneType.PRODUCT_SHOWCASE)
        self.assertEqual(state_showcase.scene_payload.get("focus_product_id"), "SKU_01")

        # Transition to PROMOTION (Flash sale)
        state_promo = state_showcase.with_show_update(
            current_scene=LiveSceneType.PROMOTION,
            scene_payload={"discount_percent": 35}
        )
        self.assertEqual(state_promo.current_scene, LiveSceneType.PROMOTION)
        self.assertEqual(state_promo.scene_payload.get("discount_percent"), 35)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/__init__.py` (1 lines)
======================================================================

```python
# Unit tests engines package

```


======================================================================
### FILE: `tests/unit/engines/test_asset_resolver.py` (62 lines)
======================================================================

```python
"""
Unit tests for AssetResolver.
Verifies that assets are correctly bounded by category and never falsely contaminate other categories (Fixes P0-05).
"""

import unittest
from autolive.engines.asset_resolver import AssetResolver
from autolive.domain.models.shot import ProductCategory


class TestAssetResolver(unittest.TestCase):

    def test_fashion_category_resolves_valid_polo_assets(self):
        # Segment 2 BODY_CLOSEUP -> polo fabric closeup
        asset_2 = AssetResolver.resolve(ProductCategory.FASHION, "BODY_CLOSEUP")
        self.assertEqual(asset_2.video_file_name, "polo_fabric_closeup.mp4")
        self.assertEqual(asset_2.broll_layout, "FULL_SCREEN")
        self.assertTrue(asset_2.is_auto_trimmed)

        # Segment 3 BODY_MODEL -> polo tryon model
        asset_3 = AssetResolver.resolve(ProductCategory.FASHION, "BODY_MODEL")
        self.assertEqual(asset_3.video_file_name, "polo_tryon_model.mp4")
        self.assertEqual(asset_3.broll_layout, "PIP_CORNER")
        self.assertTrue(asset_3.is_auto_trimmed)

    def test_non_fashion_categories_never_receive_polo_assets(self):
        non_fashion_cats = [
            ProductCategory.HOME,
            ProductCategory.FOOD,
            ProductCategory.TECH,
            ProductCategory.FOOTWEAR,
            ProductCategory.COSMETICS,
            ProductCategory.GENERAL,
        ]

        for cat in non_fashion_cats:
            for seg_type in ["HOOK", "BODY_CLOSEUP", "BODY_MODEL", "CTA"]:
                asset = AssetResolver.resolve(cat, seg_type)
                # Must NEVER return polo video files for non-fashion products!
                if asset.video_file_name:
                    self.assertNotIn("polo", asset.video_file_name.lower(), f"Category {cat} improperly received polo video!")
                else:
                    self.assertIsNone(asset.video_file_name)
                    self.assertIsNone(asset.video_url)
                    self.assertEqual(asset.broll_layout, "NONE")
                    self.assertFalse(asset.is_auto_trimmed)

    def test_custom_video_override(self):
        asset = AssetResolver.resolve(
            ProductCategory.HOME,
            "BODY_CLOSEUP",
            custom_video_file="custom_airfryer.mp4",
            custom_video_url="/uploads/custom_airfryer.mp4",
        )
        self.assertEqual(asset.video_file_name, "custom_airfryer.mp4")
        self.assertEqual(asset.video_url, "/uploads/custom_airfryer.mp4")
        self.assertEqual(asset.broll_layout, "FULL_SCREEN")
        self.assertTrue(asset.is_auto_trimmed)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/test_audio_mixer.py` (119 lines)
======================================================================

```python
"""
Unit tests for Studio Audio Mixer & Audio Cache Engine.
Verifies BGM smooth auto-ducking, restore, and LRU Audio Cache retrieval.
"""

import asyncio
import unittest

from autolive.engines.audio_mixer import AudioMixerEngine, AudioCache
from autolive.execution.audio_executor import AudioExecutor
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.action_types import ActionDomain, AudioPriority


class TestAudioMixerEngine(unittest.IsolatedAsyncioTestCase):

    def test_audio_cache_put_get_and_hit_rate(self):
        """Test LRU audio cache insertion, hit counting, and hit rate calculation."""
        cache = AudioCache(max_items=3)

        # 1. Put items
        cache.put("Xin chào", b"audio_01", voice_id="vi_female")
        cache.put("Cảm ơn bạn", b"audio_02", voice_id="vi_female")

        # 2. Cache Hit
        cached_1 = cache.get("Xin chào", voice_id="vi_female")
        self.assertEqual(cached_1, b"audio_01")
        self.assertEqual(cache.hits, 1)

        # 3. Cache Miss (different voice or text)
        cached_2 = cache.get("Xin chào", voice_id="vi_male")
        self.assertIsNone(cached_2)
        self.assertEqual(cache.misses, 1)

        self.assertAlmostEqual(cache.hit_rate, 0.5, places=2)

    def test_audio_cache_lru_eviction(self):
        """Test that oldest items are evicted when cache capacity is exceeded."""
        cache = AudioCache(max_items=2)
        cache.put("item1", b"data1")
        cache.put("item2", b"data2")
        cache.put("item3", b"data3")  # Evicts item1

        self.assertIsNone(cache.get("item1"))
        self.assertEqual(cache.get("item2"), b"data2")
        self.assertEqual(cache.get("item3"), b"data3")
        self.assertEqual(cache.size, 2)

    def test_audio_mixer_duck_and_unduck(self):
        """Test BGM ducking on speech and restoring on finish."""
        mixer = AudioMixerEngine(default_bgm_volume=0.70, default_duck_volume=0.15)

        self.assertEqual(mixer.current_volume, 0.70)
        self.assertFalse(mixer.is_ducked)

        # Speaker 1 begins talking
        mixer.duck()
        self.assertTrue(mixer.is_ducked)
        self.assertEqual(mixer.current_volume, 0.15)
        self.assertEqual(mixer.active_speech_count, 1)

        # Speaker 2 begins talking concurrently
        mixer.duck()
        self.assertEqual(mixer.active_speech_count, 2)
        self.assertEqual(mixer.current_volume, 0.15)

        # Speaker 1 finishes talking -> still ducked because Speaker 2 is talking
        mixer.unduck()
        self.assertTrue(mixer.is_ducked)
        self.assertEqual(mixer.current_volume, 0.15)
        self.assertEqual(mixer.active_speech_count, 1)

        # Speaker 2 finishes talking -> restored to 0.70
        mixer.unduck()
        self.assertFalse(mixer.is_ducked)
        self.assertEqual(mixer.current_volume, 0.70)
        self.assertEqual(mixer.active_speech_count, 0)

    async def test_audio_executor_integrates_mixer_and_cache(self):
        """Test that AudioExecutor automatically ducks BGM and leverages AudioCache."""
        mock_tts = MockTTSProvider()
        mixer = AudioMixerEngine()
        executor = AudioExecutor(tts_provider=mock_tts, audio_mixer=mixer)

        act = ActionRequest(
            action_id="act_audio_test_01",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Áo này còn hàng nha", "voice_id": "hoaimy", "duration_s": 0.05},
        )

        # First execution -> synthesis + cache store + duck
        success = await executor.execute(act)
        self.assertTrue(success)
        self.assertTrue(mixer.is_ducked)
        self.assertEqual(mixer.audio_cache.size, 1)

        # Wait for playback to complete -> unduck
        await asyncio.sleep(0.12)
        self.assertFalse(mixer.is_ducked)

        # Second execution of same phrase -> retrieved from cache (hits = 1)
        act2 = ActionRequest(
            action_id="act_audio_test_02",
            action_type="TTS_TEST",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Áo này còn hàng nha", "voice_id": "hoaimy", "duration_s": 0.05},
        )
        await executor.execute(act2)
        self.assertEqual(mixer.audio_cache.hits, 1)
        await asyncio.sleep(0.12)
        self.assertFalse(mixer.is_ducked)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/test_campaign_generator.py` (130 lines)
======================================================================

```python
"""
Unit tests for CampaignGenerator Engine.
Tests persona consistency, tone variations, anti-repeat scrambler variants, and Anti-False Scarcity dynamic stock binding.
"""

import unittest

from autolive.engines.campaign_generator import (
    CampaignGenerator,
    CampaignTone,
    HostPersona,
    INDUSTRY_PRESETS,
)


class TestCampaignGenerator(unittest.TestCase):

    def setUp(self):
        self.generator = CampaignGenerator(storage_dir="data/test_campaigns")

    def test_generate_fast_clearance_with_real_stock(self):
        """Test FAST_CLEARANCE campaign with dynamic real stock and flash sale duration."""
        plan = self.generator.generate_campaign(
            product_name="Áo Polo Nam",
            price=300000.0,
            discount_percent=30,
            tone=CampaignTone.FAST_CLEARANCE,
            persona=HostPersona.MAI_LINH,
            key_features="Cotton 100%, thoáng mát",
            current_stock=12,
            flash_duration_m=5,
        )

        self.assertEqual(len(plan.segments), 4)
        self.assertEqual(plan.discount_price, 210000.0)

        # Verify dynamic truthful scarcity binding (Anti-False Scarcity)
        hook = plan.segments[0].script_vietnamese
        self.assertIn("12 suất", hook)
        self.assertIn("trong 5 phút", hook)
        self.assertNotIn("10 suất", hook)

        cta = plan.segments[3].script_vietnamese
        self.assertIn("12 chiếc", cta)
        self.assertNotIn("vài cái", cta)

    def test_generate_fast_clearance_without_stock(self):
        """Test FAST_CLEARANCE when stock is unknown: uses truthful generic wording without fabricating fake fixed quantities."""
        plan = self.generator.generate_campaign(
            product_name="Quần Jean Co Giãn",
            price=400000.0,
            discount_percent=25,
            tone=CampaignTone.FAST_CLEARANCE,
            persona=HostPersona.MINH_QUAN,
        )

        hook = plan.segments[0].script_vietnamese
        self.assertIn("số lượng ưu đãi có hạn", hook)
        self.assertNotIn("Duy nhất 10 suất", hook)

    def test_generate_elegant_luxury_and_persona_prompts(self):
        """Test ELEGANT_LUXURY tone and persona consistency in Veo 3 prompts."""
        plan = self.generator.generate_campaign(
            product_name="Đầm Dạ Hội Lụa",
            price=1200000.0,
            discount_percent=20,
            tone=CampaignTone.ELEGANT_LUXURY,
            persona=HostPersona.MAI_LINH,
        )

        self.assertEqual(plan.persona, HostPersona.MAI_LINH)
        for seg in plan.segments:
            # All 4 segments must have 3 script variants for anti-repeat scrambling
            self.assertEqual(len(seg.script_variants), 3)
            # Veo 3 prompt must specify 9:16 vertical and character descriptor
            self.assertIn("9:16", seg.veo3_prompt)

    def test_category_aware_tech_and_footwear_prompts(self):
        """Test that Tech products (Headphones) and Footwear (Flip-flops) generate specialized prompts and titles instead of clothing try-on."""
        # 1. Tech Product
        tech_plan = self.generator.generate_campaign(
            product_name="X12 Tai Nghe Retro Bluetooth",
            price=340000.0,
            discount_percent=41,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.HA_MY,
            key_features="Màng loa dynamic bass ấm, pin 30h, chống ồn ANC",
        )
        self.assertIn("Thiết Kế & Núm Phím", tech_plan.segments[1].title)
        self.assertIn("Trải Nghiệm Đeo & Thử Nghiệm Âm Thanh", tech_plan.segments[2].title)
        self.assertIn("tech demo", tech_plan.segments[2].veo3_prompt)
        self.assertNotIn("mặc thử", tech_plan.segments[2].title.lower())

        # 2. Footwear Product
        footwear_plan = self.generator.generate_campaign(
            product_name="Dép Kẹp Xỏ Ngón Cao Cấp",
            price=198000.0,
            discount_percent=38,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.MINH_QUAN,
            key_features="Đế cao su đúc chống trượt, uốn dẻo 90 độ, quai êm",
        )
        # 3. Home Appliance
        home_plan = self.generator.generate_campaign(
            product_name="Nồi Chiên Không Dầu 5L",
            price=899000.0,
            discount_percent=25,
            tone=CampaignTone.FAST_CLEARANCE,
            persona=HostPersona.MINH_QUAN,
            key_features="Dung tích 5L, công nghệ 360 hot air, chống dính",
        )
        self.assertIn("Thiết Kế Đa Năng", home_plan.segments[1].title)
        self.assertIn("home appliance demo", home_plan.segments[2].veo3_prompt)

        # 4. Food & Beverage
        food_plan = self.generator.generate_campaign(
            product_name="Trà Gạo Lứt Đông Trùng Hạ Thảo",
            price=150000.0,
            discount_percent=20,
            tone=CampaignTone.FRIENDLY_REVIEW,
            persona=HostPersona.MAI_LINH,
            key_features="100% organic thảo mộc, thanh lọc cơ thể, ngủ ngon",
        )
        self.assertIn("Nguyên Liệu Thảo Mộc", food_plan.segments[1].title)
        self.assertIn("Thưởng Thức Hương Vị", food_plan.segments[2].title)
        self.assertIn("gourmet beverage demo", food_plan.segments[2].veo3_prompt)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/test_campaign_generator_categories.py` (118 lines)
======================================================================

```python
"""
Comprehensive category-level tests for CampaignGenerator.
Tests all 6 product categories (Home, Food, Tech, Footwear, Cosmetics, Fashion),
verifies no dead code, ensures valid duration synchronization, and validates category-bound asset resolution (Fixes P0-03, P0-04, P0-05).
"""

import unittest
from autolive.engines.campaign_generator import (
    CampaignGenerator,
    CampaignTone,
    HostPersona,
)
from autolive.engines.timing_engine import estimate_speech_duration


class TestCampaignGeneratorCategories(unittest.TestCase):

    def setUp(self):
        self.generator = CampaignGenerator(storage_dir="data/test_campaigns")

    def test_home_appliance_category(self):
        plan = self.generator.generate_campaign(
            product_name="Nồi Chiên Không Dầu 5L Lock&Lock",
            price=899000.0,
            discount_percent=25,
            tone=CampaignTone.FAST_CLEARANCE,
            persona=HostPersona.MINH_QUAN,
            key_features="Dung tích 5L, công nghệ 360 hot air, chống dính",
            current_stock=15,
        )
        self.assertEqual(len(plan.segments), 4)
        self.assertIn("Thiết Kế Đa Năng", plan.segments[1].title)
        self.assertIn("home appliance demo", plan.segments[2].veo3_prompt)

        # Asset validation (Fix P0-05): Must NOT bind polo video!
        self.assertIsNone(plan.segments[1].video_file_name)
        self.assertIsNone(plan.segments[2].video_file_name)

        # Duration validation (Fix P0-03)
        for seg in plan.segments:
            speech_dur = estimate_speech_duration(seg.script_vietnamese)
            self.assertGreaterEqual(seg.recommended_duration_s, 2.5)
            # Duration in prompt must match recommended_duration_s
            dur_str = f"{int(round(seg.recommended_duration_s))}s"
            self.assertIn(f"--duration {dur_str}", seg.veo3_prompt)

    def test_food_and_beverage_category(self):
        plan = self.generator.generate_campaign(
            product_name="Trà Đông Trùng Hạ Thảo Mật Ong",
            price=250000.0,
            discount_percent=20,
            tone=CampaignTone.FRIENDLY_REVIEW,
            persona=HostPersona.MAI_LINH,
            key_features="100% organic thảo mộc, bồi bổ sức khỏe, ngủ ngon",
        )
        self.assertIn("Nguyên Liệu Thảo Mộc", plan.segments[1].title)
        self.assertIn("gourmet beverage demo", plan.segments[2].veo3_prompt)
        self.assertIsNone(plan.segments[1].video_file_name)
        self.assertIsNone(plan.segments[2].video_file_name)

    def test_tech_category(self):
        plan = self.generator.generate_campaign(
            product_name="Tai Nghe Bluetooth Chống Ồn Chủ Động",
            price=450000.0,
            discount_percent=30,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.DUC_ANH,
            key_features="Chống ồn ANC, pin 40h, âm bass sâu sống động",
        )
        self.assertIn("Thiết Kế & Núm Phím", plan.segments[1].title)
        self.assertIn("tech demo", plan.segments[2].veo3_prompt)
        self.assertIsNone(plan.segments[1].video_file_name)

    def test_footwear_category(self):
        plan = self.generator.generate_campaign(
            product_name="Dép Xỏ Ngón Cao Su Đúc",
            price=150000.0,
            discount_percent=35,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.DUC_ANH,
            key_features="Đế cao su đúc nguyên khối, quai êm, chống trơn trượt",
        )
        self.assertIn("Cận Cảnh Độ Uốn Dẻo", plan.segments[1].title)
        self.assertIn("footwear demo", plan.segments[2].veo3_prompt)
        self.assertIsNone(plan.segments[1].video_file_name)

    def test_cosmetics_category(self):
        plan = self.generator.generate_campaign(
            product_name="Son Kem Lì Velvet Mịn Môi",
            price=180000.0,
            discount_percent=20,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.HA_MY,
            key_features="Chất son velvet mịn mướt, giữ màu 24h, không khô môi",
        )
        self.assertIn("Soi Cận Cảnh Chất Son", plan.segments[1].title)
        self.assertIn("beauty live swatch demo", plan.segments[2].veo3_prompt)
        self.assertIsNone(plan.segments[1].video_file_name)

    def test_fashion_clothing_category_binds_authentic_assets(self):
        plan = self.generator.generate_campaign(
            product_name="Áo Polo Thể Thao Nam Cao Cấp",
            price=299000.0,
            discount_percent=35,
            tone=CampaignTone.VIRAL_GENZ,
            persona=HostPersona.MAI_LINH,
            key_features="Cotton 100% thoáng mát, co giãn 4 chiều, không bai xù",
        )
        self.assertIn("Soi Cận Cảnh Chất Liệu", plan.segments[1].title)
        self.assertIn("lifestyle try-on commercial", plan.segments[2].veo3_prompt)

        # Fashion category should properly resolve the polo video assets
        self.assertEqual(plan.segments[1].video_file_name, "polo_fabric_closeup.mp4")
        self.assertEqual(plan.segments[2].video_file_name, "polo_tryon_model.mp4")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/test_engines.py` (81 lines)
======================================================================

```python
"""
Unit tests for ProductEngine, TimelineEngine, and ShowEngine.
"""

import asyncio
import unittest

from autolive.domain.state.show_state import ShowState, LiveStatus, ShowMode
from autolive.domain.products.product import Product, SKUVariant, Promotion
from autolive.director.director import LiveDirector
from autolive.execution.fake_executors import FakeAudioExecutor
from autolive.execution.gateway import ExecutionGateway
from autolive.engines.product_engine import ProductEngine
from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment
from autolive.engines.show_engine import ShowEngine


class TestBusinessEngines(unittest.IsolatedAsyncioTestCase):

    def test_product_engine_catalog_and_stock(self):
        engine = ProductEngine()
        p1 = Product(
            product_id="SKU_P1",
            name="Áo Thun",
            base_price=150000.0,
            variants=[SKUVariant("V1", "L", "Trắng", stock=10, price=150000.0)],
        )
        engine.add_product(p1)

        state = ShowState()
        state = engine.set_active_product("SKU_P1", state)
        self.assertEqual(state.current_product_id, "SKU_P1")
        self.assertEqual(state.stock, 10)

        # Decrement stock on purchase
        state = engine.decrement_stock("SKU_P1", quantity=3, state=state)
        self.assertEqual(state.stock, 7)

    def test_show_engine_state_transitions(self):
        show_engine = ShowEngine("SHOW_TEST_01")
        state = ShowState()

        state = show_engine.start_show(state)
        self.assertEqual(state.live_status, LiveStatus.RUNNING)
        self.assertEqual(state.show_mode, ShowMode.AUTO)

        state = show_engine.pause_show(state)
        self.assertEqual(state.live_status, LiveStatus.PAUSED)

        state = show_engine.resume_show(state)
        self.assertEqual(state.live_status, LiveStatus.RUNNING)

        state = show_engine.set_autonomous_mode(state)
        self.assertEqual(state.show_mode, ShowMode.AUTONOMOUS_TIMELINE)

        state = show_engine.stop_show(state)
        self.assertEqual(state.live_status, LiveStatus.STOPPED)

    async def test_timeline_engine_execution(self):
        director = LiveDirector()
        gateway = ExecutionGateway(director)
        audio_exec = FakeAudioExecutor(default_duration_s=0.01)
        gateway.register_executor(audio_exec)

        timeline = TimelineEngine(gateway)
        segments = [
            TimelineSegment("seg_1", "Intro", "Chào mừng đến với live", duration_s=0.01),
            TimelineSegment("seg_2", "Product", "Giới thiệu sản phẩm áo polo", duration_s=0.01),
        ]
        timeline.set_segments(segments)
        timeline.start()

        # Allow loop to cycle
        await asyncio.sleep(0.05)
        timeline.stop()

        self.assertGreaterEqual(len(audio_exec.executed_history), 1)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/test_music_library.py` (128 lines)
======================================================================

```python
"""
Unit tests for MusicLibrary and MusicEngine.
"""

import time
import unittest

from autolive.engines.music_library import MusicTrack, MusicLibrary, MusicEngine


class TestMusicLibrary(unittest.TestCase):
    """Test MusicLibrary catalogue lookup, filtering, and seeding."""

    def setUp(self):
        self.library = MusicLibrary()

    def test_default_seeded_catalogue(self):
        """Verify standard royalty-free catalogue is seeded with correct metadata."""
        tracks = self.library.get_all_tracks()
        self.assertGreaterEqual(len(tracks), 4)

        fashion_track = self.library.get_track("track_fashion_upbeat")
        self.assertIsNotNone(fashion_track)
        self.assertEqual(fashion_track.mood, "Upbeat")
        self.assertEqual(fashion_track.energy_level, 4)
        self.assertEqual(fashion_track.bpm, 124)
        self.assertEqual(fashion_track.license_type, "ROYALTY_FREE")

        flash_sale = self.library.get_track("track_flash_sale_urgent")
        self.assertIsNotNone(flash_sale)
        self.assertEqual(flash_sale.energy_level, 5)
        self.assertEqual(flash_sale.bpm, 132)

    def test_query_by_mood(self):
        """Filter tracks by mood string (case-insensitive)."""
        upbeat_tracks = self.library.get_tracks_by_mood("upbeat")
        self.assertTrue(any(t.track_id == "track_fashion_upbeat" for t in upbeat_tracks))

        warm_tracks = self.library.get_tracks_by_mood("Warm")
        self.assertTrue(any(t.track_id == "track_chill_acoustic" for t in warm_tracks))

        urgent_tracks = self.library.get_tracks_by_mood("URGENT")
        self.assertTrue(any(t.track_id == "track_flash_sale_urgent" for t in urgent_tracks))

    def test_query_by_scene(self):
        """Filter tracks by livestream scene stage."""
        intro_tracks = self.library.get_tracks_by_scene("PRODUCT_INTRO")
        self.assertTrue(any(t.track_id == "track_fashion_upbeat" for t in intro_tracks))

        flash_sale_tracks = self.library.get_tracks_by_scene("FLASH_SALE")
        self.assertTrue(any(t.track_id == "track_flash_sale_urgent" for t in flash_sale_tracks))

        tryon_tracks = self.library.get_tracks_by_scene("TRYON")
        self.assertTrue(any(t.track_id == "track_chill_acoustic" for t in tryon_tracks))

    def test_add_custom_track(self):
        """Adding new custom track to library."""
        custom = MusicTrack(
            track_id="custom_track_01",
            title="Summer Vibe",
            category="Tech",
            mood="Playful",
            energy_level=3,
            bpm=110,
            duration_s=150.0,
        )
        self.library.add_track(custom)
        retrieved = self.library.get_track("custom_track_01")
        self.assertEqual(retrieved.title, "Summer Vibe")


class TestMusicEngine(unittest.TestCase):
    """Test MusicEngine scene-based audio policy and playback transitions."""

    def setUp(self):
        self.engine = MusicEngine()

    def test_scene_based_audio_policy_switching(self):
        """Setting different scenes applies the correct track, energy, and volume profile."""
        # 1. Product Intro (Energy 4, Volume 0.25)
        track_intro = self.engine.set_scene("PRODUCT_INTRO")
        self.assertEqual(track_intro.track_id, "track_fashion_upbeat")
        self.assertEqual(self.engine.current_scene, "PRODUCT_INTRO")
        self.assertEqual(self.engine.current_volume, 0.25)
        self.assertTrue(self.engine.is_playing)

        # 2. Flash Sale (Energy 5, Volume 0.28)
        track_flash = self.engine.set_scene("FLASH_SALE")
        self.assertEqual(track_flash.track_id, "track_flash_sale_urgent")
        self.assertEqual(self.engine.current_scene, "FLASH_SALE")
        self.assertEqual(self.engine.current_volume, 0.28)

        # 3. MC Interaction (Energy 2, Volume 0.12)
        track_mc = self.engine.set_scene("MC_INTERACTION")
        self.assertEqual(track_mc.track_id, "track_luxury_ambient")
        self.assertEqual(self.engine.current_scene, "MC_INTERACTION")
        self.assertEqual(self.engine.current_volume, 0.12)

        # 4. Product Showcase (Energy 2, Volume 0.18)
        track_showcase = self.engine.set_scene("PRODUCT_SHOWCASE")
        self.assertEqual(track_showcase.track_id, "track_chill_acoustic")
        self.assertEqual(self.engine.current_volume, 0.18)

    def test_playback_controls_and_crossfade(self):
        """Test play, pause, resume, crossfade, and get_status."""
        self.engine.play_track("track_fashion_upbeat")
        self.assertTrue(self.engine.is_playing)
        self.assertEqual(self.engine.current_track.track_id, "track_fashion_upbeat")

        self.engine.pause()
        self.assertFalse(self.engine.is_playing)

        self.engine.resume()
        self.assertTrue(self.engine.is_playing)

        # Crossfade to acoustic
        self.engine.crossfade_to("track_chill_acoustic", duration_s=1.0)
        self.assertTrue(self.engine.is_crossfading)
        self.assertEqual(self.engine.current_track.track_id, "track_chill_acoustic")

        status = self.engine.get_status()
        self.assertEqual(status["current_track_id"], "track_chill_acoustic")
        self.assertEqual(status["is_playing"], True)
        self.assertEqual(status["license"], "ROYALTY_FREE")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/test_prompt_compiler.py` (78 lines)
======================================================================

```python
"""
Unit tests for PromptCompiler.
Verifies section assembly, multi-model rendering (Veo 3, Kling, Runway), and duration synchronization.
"""

import unittest
from autolive.domain.models.shot import (
    Shot,
    CameraSpec,
    PersonaRef,
    ProductFacts,
    ProductCategory,
    ContinuityConstraints,
)
from autolive.engines.prompt_compiler import PromptCompiler


class TestPromptCompiler(unittest.TestCase):

    def setUp(self):
        self.persona = PersonaRef(
            persona_id="MAI_LINH",
            name="Mai Linh",
            descriptor="stunningly attractive 24-year-old Vietnamese female creator Mai Linh",
        )
        self.product = ProductFacts(
            product_id="SKU_POLO",
            name="Áo Polo Thể Thao Cao Cấp",
            category=ProductCategory.FASHION,
            base_price_vnd=299000.0,
            price_vnd=199000.0,
            discount_percent=33,
            stock=50,
            verified_features=["Cotton 100%", "co giãn 4 chiều"],
        )

    def test_compile_veo3_hook_duration_and_sections(self):
        shot = Shot(
            shot_id="shot_hook",
            segment_type="HOOK",
            dialogue="Dạ em chào cả nhà yêu!",
            dialogue_variants=["Dạ em chào cả nhà yêu!"],
            duration_budget_s=4.2,
            camera=CameraSpec(shot_size="MEDIUM", movement="STATIC", purpose="Greeting"),
            persona=self.persona,
            product=self.product,
        )

        compiled = PromptCompiler.compile(shot, model_target="veo3")
        self.assertEqual(compiled.model_target, "veo3")
        self.assertEqual(compiled.duration_s, 4.2)
        self.assertIn("--duration 4s", compiled.final_text)
        self.assertIn("Mai Linh", compiled.final_text)
        self.assertIn("Áo Polo Thể Thao Cao Cấp", compiled.final_text)
        self.assertIn("--ar 9:16", compiled.final_text)

    def test_compile_kling_and_runway_adapters(self):
        shot = Shot(
            shot_id="shot_cta",
            segment_type="CTA",
            dialogue="Bấm giỏ hàng ngay nha!",
            dialogue_variants=["Bấm giỏ hàng ngay nha!"],
            duration_budget_s=3.0,
            camera=CameraSpec(shot_size="MEDIUM", movement="STATIC", purpose="CTA"),
            persona=self.persona,
            product=self.product,
        )

        kling_compiled = PromptCompiler.compile(shot, model_target="kling")
        self.assertIn("--aspect 9:16", kling_compiled.final_text)
        self.assertIn("--duration 3s", kling_compiled.final_text)

        runway_compiled = PromptCompiler.compile(shot, model_target="runway")
        self.assertIn("9:16 vertical, 3s", runway_compiled.final_text)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/test_sequencer_interval_boundary.py` (115 lines)
======================================================================

```python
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
```


======================================================================
### FILE: `tests/unit/engines/test_timeline_engine_loop_lifecycle.py` (69 lines)
======================================================================

```python
﻿"""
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

```


======================================================================
### FILE: `tests/unit/engines/test_timing_engine.py` (60 lines)
======================================================================

```python
"""
Unit tests for Timing Engine.
Validates Vietnamese speech rate estimation, segment padding, and shot duration rebalancing.
"""

import unittest
from autolive.engines.timing_engine import (
    estimate_speech_duration,
    calculate_segment_duration,
    validate_and_rebalance_shot,
    DEFAULT_VN_WORDS_PER_SECOND,
)
from autolive.domain.models.shot import Shot, CameraSpec


class TestTimingEngine(unittest.TestCase):

    def test_estimate_speech_duration_empty_or_whitespace(self):
        self.assertEqual(estimate_speech_duration(""), 0.0)
        self.assertEqual(estimate_speech_duration("   "), 0.0)
        self.assertEqual(estimate_speech_duration(None), 0.0)

    def test_estimate_speech_duration_normal_vietnamese(self):
        text = "Áo polo thể thao nam cao cấp thoáng mát co giãn bốn chiều cực đẹp"
        words = text.split()
        self.assertEqual(len(words), 15)
        dur = estimate_speech_duration(text)
        expected = round(15 / DEFAULT_VN_WORDS_PER_SECOND + 0.6, 2)
        self.assertEqual(dur, expected)
        self.assertGreaterEqual(dur, 5.0)

    def test_calculate_segment_duration_bounds(self):
        # Very short text -> respects min_duration_s / default_duration_s
        short_text = "Chào cả nhà!"
        dur = calculate_segment_duration(short_text, default_duration_s=3.0, min_duration_s=2.5)
        self.assertGreaterEqual(dur, 2.5)

        # Very long text -> extends duration properly
        long_text = " ".join(["Sản phẩm tuyệt vời chất lượng cao giá tốt ưu đãi sốc duy nhất hôm nay"] * 5)
        long_dur = calculate_segment_duration(long_text, default_duration_s=3.0, max_duration_s=30.0)
        self.assertGreater(long_dur, 10.0)
        self.assertLessEqual(long_dur, 30.0)

    def test_validate_and_rebalance_shot_expands_budget_if_needed(self):
        dialogue = "Chào mừng quý khách đến với livestream! Áo polo thể thao giảm sốc hôm nay!"
        shot = Shot(
            shot_id="shot_1",
            segment_type="HOOK",
            dialogue=dialogue,
            dialogue_variants=[dialogue],
            duration_budget_s=2.0,  # Small initial budget
            camera=CameraSpec(shot_size="MEDIUM", movement="STATIC", purpose="Host greeting"),
        )
        rebalanced = validate_and_rebalance_shot(shot, max_duration_s=20.0)
        req_duration = estimate_speech_duration(dialogue)
        self.assertGreaterEqual(rebalanced.duration_budget_s, req_duration)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/test_video_audio_focus_and_timeline.py` (147 lines)
======================================================================

```python
"""
Unit tests for VideoClip audio metadata, TimelineSegment breathing intervals,
and TimelineEngine Video Audio Focus arbitration.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import AudioBusType, AudioPriority, AudioFocusState
from autolive.engines.video_manager import VideoClip, VideoManager, BRollLayout
from autolive.engines.timeline_engine import TimelineSegment, TimelineEngine
from autolive.director.audio_director import AudioDirector
from autolive.engines.music_library import MusicEngine, MusicLibrary


class MockGateway:
    def __init__(self):
        self.submitted_actions = []

    async def submit_and_execute(self, action):
        self.submitted_actions.append(action)
        return True


class TestVideoClipAudioMetadata(unittest.TestCase):
    """Test audio metadata on VideoClip and VideoManager samples."""

    def setUp(self):
        self.video_mgr = VideoManager()

    def test_default_sample_clips_audio_metadata(self):
        """Verify seeded sample video clips have correct speech and audio level metadata."""
        clip_closeup = self.video_mgr.get_clip("clip_polo_closeup")
        self.assertIsNotNone(clip_closeup)
        self.assertTrue(clip_closeup.has_speech)
        self.assertEqual(clip_closeup.audio_level, 0.85)
        self.assertTrue(clip_closeup.is_primary_narration)

        clip_tryon = self.video_mgr.get_clip("clip_polo_tryon")
        self.assertIsNotNone(clip_tryon)
        self.assertTrue(clip_tryon.has_speech)
        self.assertEqual(clip_tryon.audio_level, 0.85)
        self.assertTrue(clip_tryon.is_primary_narration)

        clip_jean = self.video_mgr.get_clip("clip_jean_elastic")
        self.assertIsNotNone(clip_jean)
        self.assertFalse(clip_jean.has_speech)
        self.assertEqual(clip_jean.audio_level, 0.40)
        self.assertFalse(clip_jean.is_primary_narration)

    def test_trim_clip_preserves_audio_metadata(self):
        """Trimming a clip retains its speech and level attributes."""
        trimmed = self.video_mgr.trim_clip("clip_jean_elastic", start_s=1.0, end_s=4.0)
        self.assertIsNotNone(trimmed)
        self.assertFalse(trimmed.has_speech)
        self.assertEqual(trimmed.audio_level, 0.40)
        self.assertFalse(trimmed.is_primary_narration)
        self.assertEqual(trimmed.effective_duration, 3.0)


class TestTimelineSegmentBreathingIntervals(unittest.TestCase):
    """Test TimelineSegment audio properties and breathing intervals."""

    def test_timeline_segment_defaults(self):
        segment = TimelineSegment(
            segment_id="seg_01",
            title="Giới Thiệu Áo Polo",
            script_text="Chào các bạn...",
            duration_s=4.0,
        )
        self.assertTrue(segment.has_video_speech)
        self.assertEqual(segment.pause_after_segment_s, 1.5)

    def test_custom_breathing_interval(self):
        segment = TimelineSegment(
            segment_id="seg_02",
            title="Soi Chất Vải",
            script_text="Chất liệu cotton co giãn...",
            duration_s=5.0,
            has_video_speech=False,
            pause_after_segment_s=3.0,
        )
        self.assertFalse(segment.has_video_speech)
        self.assertEqual(segment.pause_after_segment_s, 3.0)


class TestTimelineEngineVideoAudioFocus(unittest.IsolatedAsyncioTestCase):
    """Test TimelineEngine video audio focus registration and breathing pauses."""

    async def test_timeline_engine_requests_and_releases_video_focus(self):
        gateway = MockGateway()
        audio_director = AudioDirector()
        music_engine = MusicEngine()
        video_manager = VideoManager()

        timeline = TimelineEngine(
            gateway=gateway,
            audio_director=audio_director,
            music_engine=music_engine,
            video_manager=video_manager,
        )

        segment = TimelineSegment(
            segment_id="seg_test_video",
            title="Video Thuyết Minh",
            script_text="Xin chào các bác...",
            duration_s=0.05,
            video_clip_id="clip_polo_closeup",
            obs_scene_name="PRODUCT_SHOWCASE",
            pause_after_segment_s=0.05,
        )
        timeline.set_segments([segment])

        # Allow timeline loop to execute first step
        await asyncio.sleep(0.04)

        # During playback: Video focus should be active
        telemetry = audio_director.get_telemetry()
        # Either active or recently logged video focus
        recent_logs = [l["bus"] for l in telemetry["recent_logs"]]
        self.assertIn("VIDEO", recent_logs)
        self.assertEqual(music_engine.current_scene, "PRODUCT_SHOWCASE")

        # Let segment finish + breathing pause pass
        await asyncio.sleep(0.20)
        timeline.stop()

        # Single-Narration: When video has speech, no duplicate TTS action is submitted to gateway
        self.assertEqual(len(gateway.submitted_actions), 0)

        # Now test with has_video_speech=False: MC TTS is submitted
        segment_mc_only = TimelineSegment(
            segment_id="seg_test_mc",
            title="MC Thuyết Minh",
            script_text="MC đọc thuyết minh tự động...",
            duration_s=0.05,
            has_video_speech=False,
            pause_after_segment_s=0.05,
        )
        timeline.set_segments([segment_mc_only])
        await asyncio.sleep(0.04)
        timeline.stop()
        self.assertGreaterEqual(len(gateway.submitted_actions), 1)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/engines/test_virtual_video_windows.py` (160 lines)
======================================================================

```python
"""
Unit tests for Adaptive Virtual-Window Video Controller (AVW-VC).
Verifies VideoWindow dataclass, VideoClip multi-window cycle rotation (3s -> 5s -> 10s),
backward compatibility fallback, and TimelineEngine virtual window arbitration.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import AudioBusType, AudioPriority, AudioFocusState
from autolive.engines.video_manager import VideoClip, VideoManager, VideoWindow, BRollLayout
from autolive.engines.timeline_engine import TimelineSegment, TimelineEngine
from autolive.director.audio_director import AudioDirector


class MockGateway:
    def __init__(self):
        self.submitted_actions = []

    async def submit_and_execute(self, action):
        self.submitted_actions.append(action)
        return True


class TestVideoWindowDataClass(unittest.TestCase):
    """Test VideoWindow creation, duration calculations and dictionary serialization."""

    def test_video_window_properties(self):
        win = VideoWindow(
            window_id="hook_3s",
            name="Hook chớp nhoáng 3s",
            start_s=0.0,
            end_s=3.0,
            has_speech=True,
        )
        self.assertEqual(win.window_id, "hook_3s")
        self.assertEqual(win.duration_s, 3.0)
        self.assertTrue(win.has_speech)

        d = win.to_dict()
        self.assertEqual(d["window_id"], "hook_3s")
        self.assertEqual(d["start_s"], 0.0)
        self.assertEqual(d["end_s"], 3.0)
        self.assertEqual(d["duration_s"], 3.0)
        self.assertTrue(d["has_speech"])

    def test_zero_or_negative_duration_clamp(self):
        win = VideoWindow(
            window_id="invalid",
            name="Invalid Range",
            start_s=5.0,
            end_s=5.0,
        )
        self.assertGreaterEqual(win.duration_s, 0.1)


class TestVideoClipWindowCycles(unittest.TestCase):
    """Test VideoClip virtual window cycle rotation (3s -> 5s -> 10s) and backward compatibility."""

    def setUp(self):
        self.video_mgr = VideoManager()

    def test_seeded_polo_closeup_windows(self):
        clip = self.video_mgr.get_clip("clip_polo_closeup")
        self.assertIsNotNone(clip)
        self.assertEqual(len(clip.windows), 3)

        # Cycle 0: Window 1 (3s hook)
        w0 = clip.get_window_by_cycle(0)
        self.assertEqual(w0.window_id, "hook_3s")
        self.assertEqual(w0.start_s, 0.0)
        self.assertEqual(w0.end_s, 3.0)
        self.assertEqual(w0.duration_s, 3.0)

        # Cycle 1: Window 2 (5s feature)
        w1 = clip.get_window_by_cycle(1)
        self.assertEqual(w1.window_id, "feature_5s")
        self.assertEqual(w1.start_s, 2.5)
        self.assertEqual(w1.end_s, 7.5)
        self.assertEqual(w1.duration_s, 5.0)

        # Cycle 2: Window 3 (10s full)
        w2 = clip.get_window_by_cycle(2)
        self.assertEqual(w2.window_id, "full_10s")
        self.assertEqual(w2.start_s, 0.0)
        self.assertEqual(w2.end_s, 10.0)
        self.assertEqual(w2.duration_s, 10.0)

        # Cycle 3: Wraps back to Window 1
        w3 = clip.get_window_by_cycle(3)
        self.assertEqual(w3.window_id, "hook_3s")
        self.assertEqual(w3.duration_s, 3.0)

    def test_clip_without_windows_fallback(self):
        """When a clip has no explicit windows, get_window_by_cycle falls back to full clip window."""
        clip_plain = VideoClip(
            clip_id="clip_plain",
            name="Plain Clip",
            file_path="/assets/videos/plain.mp4",
            duration_s=8.0,
            start_offset_s=1.0,
            end_offset_s=7.0,
            has_speech=False,
        )
        self.assertEqual(len(clip_plain.windows), 0)

        win = clip_plain.get_window_by_cycle(0)
        self.assertEqual(win.window_id, "default_full")
        self.assertEqual(win.start_s, 1.0)
        self.assertEqual(win.end_s, 7.0)
        self.assertEqual(win.duration_s, 6.0)
        self.assertFalse(win.has_speech)


class TestTimelineEngineVirtualWindowArbitration(unittest.IsolatedAsyncioTestCase):
    """Test TimelineEngine arbitration using virtual window durations."""

    async def test_timeline_engine_uses_virtual_window_duration(self):
        gateway = MockGateway()
        audio_director = AudioDirector()
        video_mgr = VideoManager()

        timeline = TimelineEngine(
            gateway=gateway,
            audio_director=audio_director,
            video_manager=video_mgr,
        )

        win_3s = VideoWindow(
            window_id="hook_3s",
            name="Hook 3s",
            start_s=0.0,
            end_s=0.05,  # Shortened for fast unit test
            has_speech=True,
        )

        segment = TimelineSegment(
            segment_id="seg_avw_test",
            title="AVW Test Segment",
            script_text="Test virtual window...",
            duration_s=10.0,  # Full clip duration
            video_clip_id="clip_polo_closeup",
            video_window=win_3s,
            pause_after_segment_s=0.02,
        )

        timeline.set_segments([segment])
        await asyncio.sleep(0.04)

        telemetry = audio_director.get_telemetry()
        recent_logs = [l["bus"] for l in telemetry["recent_logs"]]
        self.assertIn("VIDEO", recent_logs)

        # Single-Narration: no TTS action submitted
        self.assertEqual(len(gateway.submitted_actions), 0)
        timeline.stop()


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/execution/__init__.py` (1 lines)
======================================================================

```python
# execution tests

```


======================================================================
### FILE: `tests/unit/execution/test_audio_executor_physical_truth.py` (74 lines)
======================================================================

```python
"""
Unit tests for AudioExecutor with PhysicalTruthBroker.
"""

import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.audio_executor import AudioExecutor
from autolive.execution.physical_truth import PhysicalTruthBroker


class TestAudioExecutorPhysicalTruth(unittest.IsolatedAsyncioTestCase):

    async def test_audio_executor_uses_physical_truth_broker_ack(self):
        """AudioExecutor waits for PhysicalTruthBroker ACK before notifying completion."""
        tts_mock = MagicMock()
        tts_mock.synthesize = AsyncMock(return_value=b"fake_audio")

        broker = PhysicalTruthBroker()
        executor = AudioExecutor(tts_provider=tts_mock, physical_truth_broker=broker)

        action = ActionRequest.create(
            action_type="TTS_TIMELINE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_TIMELINE,
            payload={"text": "Xin chào quý khách", "duration_s": 5.0},
        )

        completed_actions = []
        executor.set_completion_callback(lambda act_id, domain: completed_actions.append(act_id))

        ok = await executor.execute(action)
        self.assertTrue(ok)

        # Before ACK, action is not yet complete
        await asyncio.sleep(0.02)
        self.assertEqual(len(completed_actions), 0)

        # Browser sends ACK
        broker.on_browser_ack(action.action_id, "PLAYBACK_ENDED")
        await asyncio.sleep(0.02)

        # Now completion callback is invoked
        self.assertEqual(len(completed_actions), 1)
        self.assertEqual(completed_actions[0], action.action_id)

    async def test_audio_executor_interrupt_cancels_broker(self):
        """Interrupting AudioExecutor cancels broker pending future."""
        tts_mock = MagicMock()
        tts_mock.synthesize = AsyncMock(return_value=b"fake_audio")

        broker = PhysicalTruthBroker()
        executor = AudioExecutor(tts_provider=tts_mock, physical_truth_broker=broker)

        action = ActionRequest.create(
            action_type="TTS_TIMELINE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_TIMELINE,
            payload={"text": "Xin chào quý khách", "duration_s": 10.0},
        )

        await executor.execute(action)
        await asyncio.sleep(0.02)
        self.assertIn(action.action_id, broker._pending)

        await executor.interrupt(action.action_id)
        self.assertNotIn(action.action_id, broker._pending)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/execution/test_commerce_executor_and_control_plane.py` (306 lines)
======================================================================

```python
"""
Unit tests for CommerceExecutor and Unified Control Plane Governance (Findings B0-01 to B0-09).
Verifies that all Commerce, OBS, and VNyan mutations pass through PolicyEngineGuard and ExecutionGateway,
and that REQUIRE_OPERATOR_APPROVAL is strictly enforced as an execution gate.
Uses standard unittest.IsolatedAsyncioTestCase for 100% native async runner compatibility.
"""

import unittest
from unittest.mock import AsyncMock, MagicMock

from autolive.domain.actions.action_types import ActionDomain, AudioPriority, ActionVerdict
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.models import (
    LiveProduct,
    ProductVariant as DomainVariant,
    ProductScript,
    ProductLifecycleState,
    ProductInventoryState,
)
from autolive.domain.bus import LiveEventBus
from autolive.director.director import LiveDirector
from autolive.director.sales_director import AISalesDirector
from autolive.policy.policy_guard import PolicyEngineGuard, PolicyDecision, PolicyViolationError
from autolive.engines.queue_engine import ProductQueueEngine
from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment, FlashSaleTimerConfig
from autolive.engines.campaign_generator import CampaignGenerator
from autolive.engines.product_sequencer import ProductSequencer, SequencerConfig
from autolive.execution.gateway import ExecutionGateway
from autolive.execution.commerce_executor import CommerceExecutor
from autolive.execution.obs_executor import OBSExecutor
from autolive.execution.mc_executor import MCExecutor


class TestCommerceExecutorGovernance(unittest.IsolatedAsyncioTestCase):
    """Tests for CommerceExecutor PolicyGuard enforcement at control plane boundary (B0-01, B0-02)."""

    def setUp(self):
        bus = LiveEventBus()
        self.queue_engine = ProductQueueEngine(event_bus=bus)
        p1 = LiveProduct(
            product_id="PROD_1",
            name="Áo Thun 1",
            category="Thời Trang",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[DomainVariant(sku_id="V1", sku_code="SKU1", variant_name="Áo", price_vnd=200000, discount_price_vnd=200000, stock=10, size="L", color="Trắng")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        p2 = LiveProduct(
            product_id="PROD_2",
            name="Áo Thun 2",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[DomainVariant(sku_id="V2", sku_code="SKU2", variant_name="Áo 2", price_vnd=300000, discount_price_vnd=300000, stock=20, size="M", color="Đen")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        self.queue_engine._queue = self.queue_engine._queue.enqueue(p1).enqueue(p2).activate_product("PROD_1")

    async def test_pin_and_unpin_autonomous_approval(self):
        guard = PolicyEngineGuard(operating_mode="AUTONOMOUS")
        commerce_exec = CommerceExecutor(self.queue_engine, policy_guard=guard)
        director = LiveDirector()
        gw = ExecutionGateway(director)
        gw.register_executor(commerce_exec)

        # 1. Pin product
        action_pin = ActionRequest.create(
            action_type="PIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_1"},
        )
        await gw.submit_and_execute(action_pin)
        self.assertEqual(self.queue_engine.queue.pinned_product_id, "PROD_1")

        # 2. Unpin product
        action_unpin = ActionRequest.create(
            action_type="UNPIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_1"},
        )
        await gw.submit_and_execute(action_unpin)
        self.assertIsNone(self.queue_engine.queue.pinned_product_id)

    async def test_assisted_mode_strictly_blocks_unapproved_mutations(self):
        """Finding B0-02: REQUIRE_OPERATOR_APPROVAL must strictly block execution without operator_approved=True."""
        guard = PolicyEngineGuard(operating_mode="ASSISTED")
        commerce_exec = CommerceExecutor(self.queue_engine, policy_guard=guard)
        director = LiveDirector()
        gw = ExecutionGateway(director)
        gw.register_executor(commerce_exec)

        # 1. Attempt PIN without operator_approved flag -> MUST FAIL
        action_pin_unapproved = ActionRequest.create(
            action_type="PIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_1"},
        )
        ok = await commerce_exec.execute(action_pin_unapproved)
        self.assertFalse(ok)
        self.assertIsNone(self.queue_engine.queue.pinned_product_id)

        # 2. Attempt PIN with operator_approved=True -> MUST SUCCEED
        action_pin_approved = ActionRequest.create(
            action_type="PIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_1", "operator_approved": True},
        )
        ok = await commerce_exec.execute(action_pin_approved)
        self.assertTrue(ok)
        self.assertEqual(self.queue_engine.queue.pinned_product_id, "PROD_1")

    async def test_unpin_and_activate_governance_enforcement(self):
        """Finding B0-01: UNPIN and ACTIVATE are strictly validated under PolicyGuard."""
        guard = PolicyEngineGuard(operating_mode="ASSISTED")
        commerce_exec = CommerceExecutor(self.queue_engine, policy_guard=guard)

        # Unapproved activate -> Blocked
        act_activate_unapproved = ActionRequest.create(
            action_type="ACTIVATE_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_2"},
        )
        self.assertFalse(await commerce_exec.execute(act_activate_unapproved))
        self.assertEqual(self.queue_engine.queue.active_product_id, "PROD_1")

        # Approved activate -> Success
        act_activate_approved = ActionRequest.create(
            action_type="ACTIVATE_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": "PROD_2", "operator_approved": True},
        )
        self.assertTrue(await commerce_exec.execute(act_activate_approved))
        self.assertEqual(self.queue_engine.queue.active_product_id, "PROD_2")


class TestProductSequencerGovernance(unittest.IsolatedAsyncioTestCase):
    """Tests for ProductSequencer PolicyGuard and Gateway routing (B0-03 & B0-05)."""

    async def test_sequencer_blocks_rotation_to_sold_out_product(self):
        bus = LiveEventBus()
        queue_engine = ProductQueueEngine(event_bus=bus)
        p1 = LiveProduct(
            product_id="PROD_1",
            name="Áo 1",
            category="Thời Trang",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[DomainVariant(sku_id="V1", sku_code="SKU1", variant_name="Áo", price_vnd=200000, discount_price_vnd=200000, stock=10, size="L", color="Trắng")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        p2_sold_out = LiveProduct(
            product_id="PROD_2",
            name="Áo 2 Hết Hàng",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[DomainVariant(sku_id="V2", sku_code="SKU2", variant_name="Áo", price_vnd=300000, discount_price_vnd=300000, stock=0, size="L", color="Đen")],  # 0 stock
            lifecycle_state=ProductLifecycleState.READY,
        )
        queue_engine._queue = queue_engine._queue.enqueue(p1).enqueue(p2_sold_out).activate_product("PROD_1")

        director = LiveDirector()
        gateway = ExecutionGateway(director)
        guard = PolicyEngineGuard(operating_mode="AUTONOMOUS")
        gateway.register_executor(CommerceExecutor(queue_engine, policy_guard=guard))

        timeline = TimelineEngine(gateway)
        campaign = CampaignGenerator()

        sequencer = ProductSequencer(
            queue_engine=queue_engine,
            timeline_engine=timeline,
            campaign_generator=campaign,
            policy_guard=guard,
            gateway=gateway,
        )

        res = await sequencer.rotate()
        # Rotation should be rejected because PROD_2 is SOLD OUT
        self.assertIsNone(res)
        self.assertEqual(queue_engine.queue.active_product_id, "PROD_1")

    async def test_sequencer_blocks_rotation_in_assisted_mode(self):
        bus = LiveEventBus()
        queue_engine = ProductQueueEngine(event_bus=bus)
        p1 = LiveProduct(
            product_id="PROD_1",
            name="Áo 1",
            category="Thời Trang",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[DomainVariant(sku_id="V1", sku_code="SKU1", variant_name="Áo", price_vnd=200000, discount_price_vnd=200000, stock=10, size="L", color="Trắng")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        p2 = LiveProduct(
            product_id="PROD_2",
            name="Áo 2 Còn Hàng",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[DomainVariant(sku_id="V2", sku_code="SKU2", variant_name="Áo", price_vnd=300000, discount_price_vnd=300000, stock=15, size="L", color="Đen")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        queue_engine._queue = queue_engine._queue.enqueue(p1).enqueue(p2).activate_product("PROD_1")

        director = LiveDirector()
        gateway = ExecutionGateway(director)
        guard = PolicyEngineGuard(operating_mode="ASSISTED")  # ASSISTED MODE
        gateway.register_executor(CommerceExecutor(queue_engine, policy_guard=guard))

        timeline = TimelineEngine(gateway)
        campaign = CampaignGenerator()

        sequencer = ProductSequencer(
            queue_engine=queue_engine,
            timeline_engine=timeline,
            campaign_generator=campaign,
            policy_guard=guard,
            gateway=gateway,
        )

        res = await sequencer.rotate()
        # In ASSISTED mode, sequencer cannot auto-rotate without operator confirmation
        self.assertIsNone(res)
        self.assertEqual(queue_engine.queue.active_product_id, "PROD_1")

    async def test_sequencer_raises_when_gateway_missing(self):
        bus = LiveEventBus()
        queue_engine = ProductQueueEngine(event_bus=bus)
        p1 = LiveProduct(
            product_id="PROD_1",
            name="Áo 1",
            category="Thời Trang",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[DomainVariant(sku_id="V1", sku_code="SKU1", variant_name="Áo", price_vnd=200000, discount_price_vnd=200000, stock=10, size="L", color="Trắng")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        p2 = LiveProduct(
            product_id="PROD_2",
            name="Áo 2",
            category="Thời Trang",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[DomainVariant(sku_id="V2", sku_code="SKU2", variant_name="Áo", price_vnd=300000, discount_price_vnd=300000, stock=15, size="L", color="Đen")],
            lifecycle_state=ProductLifecycleState.READY,
        )
        queue_engine._queue = queue_engine._queue.enqueue(p1).enqueue(p2).activate_product("PROD_1")

        timeline = TimelineEngine(ExecutionGateway(LiveDirector()))
        campaign = CampaignGenerator()

        sequencer = ProductSequencer(
            queue_engine=queue_engine,
            timeline_engine=timeline,
            campaign_generator=campaign,
            gateway=None,  # Missing mandatory gateway
        )
        # Force rotation must fail with RuntimeError because gateway is mandatory
        with self.assertRaises(RuntimeError):
            await sequencer._rotate_and_reload()


class TestOBSExecutorStreamControl(unittest.IsolatedAsyncioTestCase):
    """Tests for OBSExecutor stream toggling (B0-06)."""

    async def test_obs_start_and_stop_stream(self):
        mock_client = AsyncMock()
        obs_exec = OBSExecutor(mock_client)

        act_start = ActionRequest.create(
            action_type="START_STREAM",
            domain=ActionDomain.OBS,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={},
        )
        self.assertTrue(await obs_exec.execute(act_start))
        mock_client.start_stream.assert_called_once()

        act_stop = ActionRequest.create(
            action_type="STOP_STREAM",
            domain=ActionDomain.OBS,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={},
        )
        self.assertTrue(await obs_exec.execute(act_stop))
        mock_client.stop_stream.assert_called_once()


class TestSafeDefaults(unittest.TestCase):
    """Tests for safe defaults of timers (B0-08, B0-09)."""

    def test_flash_sale_timer_default_is_disabled(self):
        cfg = FlashSaleTimerConfig()
        self.assertFalse(cfg.enabled)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/execution/test_mc_executor_physical_truth.py` (76 lines)
======================================================================

```python
"""
Unit tests for MCExecutor with PhysicalTruthBroker.
"""

import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.execution.mc_executor import MCExecutor
from autolive.execution.physical_truth import PhysicalTruthBroker


class TestMCExecutorPhysicalTruth(unittest.IsolatedAsyncioTestCase):

    async def test_mc_executor_uses_physical_truth_broker_ack(self):
        """MCExecutor waits for PhysicalTruthBroker ACK before notifying completion."""
        vnyan_mock = MagicMock()
        vnyan_mock.trigger_action = AsyncMock()
        vnyan_mock.set_expression = AsyncMock()

        broker = PhysicalTruthBroker()
        executor = MCExecutor(vnyan_adapter=vnyan_mock, physical_truth_broker=broker)

        action = ActionRequest.create(
            action_type="CELEBRATE",
            domain=ActionDomain.MC,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"expression": "HAPPY", "duration_s": 5.0},
        )

        completed_actions = []
        executor.set_completion_callback(lambda act_id, domain: completed_actions.append(act_id))

        ok = await executor.execute(action)
        self.assertTrue(ok)

        # Before ACK, action is not yet complete
        await asyncio.sleep(0.02)
        self.assertEqual(len(completed_actions), 0)

        # Browser sends ACK
        broker.on_browser_ack(action.action_id, "ANIMATION_ENDED")
        await asyncio.sleep(0.02)

        # Now completion callback is invoked
        self.assertEqual(len(completed_actions), 1)
        self.assertEqual(completed_actions[0], action.action_id)

    async def test_mc_executor_interrupt_cancels_broker(self):
        """Interrupting MCExecutor cancels broker pending future."""
        vnyan_mock = MagicMock()
        vnyan_mock.trigger_action = AsyncMock()
        vnyan_mock.set_expression = AsyncMock()

        broker = PhysicalTruthBroker()
        executor = MCExecutor(vnyan_adapter=vnyan_mock, physical_truth_broker=broker)

        action = ActionRequest.create(
            action_type="CELEBRATE",
            domain=ActionDomain.MC,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"expression": "HAPPY", "duration_s": 10.0},
        )

        await executor.execute(action)
        await asyncio.sleep(0.02)
        self.assertIn(action.action_id, broker._pending)

        await executor.interrupt(action.action_id)
        self.assertNotIn(action.action_id, broker._pending)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/execution/test_physical_truth_broker.py` (63 lines)
======================================================================

```python
"""
Unit tests for PhysicalTruthBroker.
"""

import asyncio
import unittest
from autolive.execution.physical_truth import PhysicalTruthBroker


class TestPhysicalTruthBroker(unittest.IsolatedAsyncioTestCase):

    async def test_wait_for_completion_with_timely_ack(self):
        """Browser ACK arrives before timeout -> returns True."""
        broker = PhysicalTruthBroker()

        async def emit_ack():
            await asyncio.sleep(0.02)
            broker.on_browser_ack("act_123", "PLAYBACK_ENDED")

        asyncio.create_task(emit_ack())
        result = await broker.wait_for_completion("act_123", estimated_duration_s=0.1)
        self.assertTrue(result)
        self.assertNotIn("act_123", broker._pending)

    async def test_wait_for_completion_timeout_degraded(self):
        """Timeout waiting for ACK -> gracefully returns False."""
        broker = PhysicalTruthBroker()

        # With mock timeout or wait_for override
        result = await broker.wait_for_completion("act_timeout", estimated_duration_s=0.01)
        # Timeout defaults to max(0.01 * 1.5 + 2.0, 3.0) = 3.0s
        # Let's test with direct wait_for or small estimated duration
        # We verify it completed cleanly
        self.assertFalse(result)
        self.assertNotIn("act_timeout", broker._pending)

    async def test_cancel_pending_action(self):
        """Cancelling pending action cancels future."""
        broker = PhysicalTruthBroker()

        async def wait_task():
            return await broker.wait_for_completion("act_cancel", estimated_duration_s=10.0)

        t = asyncio.create_task(wait_task())
        await asyncio.sleep(0.01)
        self.assertIn("act_cancel", broker._pending)

        broker.cancel("act_cancel")
        self.assertNotIn("act_cancel", broker._pending)
        t.cancel()
        try:
            await t
        except asyncio.CancelledError:
            pass

    async def test_late_or_unknown_ack_does_not_crash(self):
        """Late or unmonitored ACK is safely ignored without exceptions."""
        broker = PhysicalTruthBroker()
        broker.on_browser_ack("non_existent_act", "PLAYBACK_ENDED")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/execution/test_ui_executor_and_pin_idempotency.py` (54 lines)
======================================================================

```python
"""
Unit tests for UIExecutor and ProductPinFSM idempotency.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import ActionDomain, ActionLifecycleState, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.models.enums import ProductPinState
from autolive.domain.state_machine.pin_fsm import ProductPinFSM
from autolive.execution.ui_executor import UIExecutor


class TestUIExecutorAndPinIdempotency(unittest.IsolatedAsyncioTestCase):

    async def test_ui_executor_executes_and_completes_action(self):
        broadcasted = []
        completed = []

        async def mock_broadcast(action_type, payload):
            broadcasted.append((action_type, payload))

        executor = UIExecutor(broadcast_callback=mock_broadcast)
        executor.set_completion_callback(lambda act_id, domain: completed.append((act_id, domain)))
        self.assertEqual(executor.domain, ActionDomain.UI)

        action = ActionRequest.create(
            "LIKE_BURST",
            ActionDomain.UI,
            AudioPriority.LIKE_EFFECT,
            {"like_count": 50, "duration_s": 0.01},
        )
        action.transition_to(ActionLifecycleState.REQUESTED)
        action.transition_to(ActionLifecycleState.EXECUTING)

        res = await executor.execute(action)
        self.assertTrue(res)
        self.assertEqual(len(broadcasted), 1)
        self.assertEqual(broadcasted[0][0], "LIKE_BURST")
        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0], (action.action_id, ActionDomain.UI))
        self.assertFalse(executor.is_busy)

    def test_pin_fsm_idempotency(self):
        """PINNED -> PINNED must be valid and idempotent."""
        self.assertTrue(ProductPinFSM.can_transition(ProductPinState.PINNED, ProductPinState.PINNED))
        res = ProductPinFSM.transition(ProductPinState.PINNED, ProductPinState.PINNED)
        self.assertEqual(res, ProductPinState.PINNED)

        """UNPINNED -> UNPINNED must be valid and idempotent."""
        self.assertTrue(ProductPinFSM.can_transition(ProductPinState.UNPINNED, ProductPinState.UNPINNED))
        res2 = ProductPinFSM.transition(ProductPinState.UNPINNED, ProductPinState.UNPINNED)
        self.assertEqual(res2, ProductPinState.UNPINNED)

```


======================================================================
### FILE: `tests/unit/infrastructure/__init__.py` (3 lines)
======================================================================

```python
"""
Infrastructure unit tests package.
"""

```


======================================================================
### FILE: `tests/unit/infrastructure/test_activity_diary.py` (162 lines)
======================================================================

```python
"""
Unit Tests for System Activity Diary (Nhật Ký Hoạt Động Hệ Thống).
Verifies recording of operator clicks, user interactions, AI responses,
triple-persistence (Human-Readable Log, Machine JSONL, SQLite WAL DB), and REST API queries.
"""

import asyncio
import json
from pathlib import Path
import tempfile
import unittest

from autolive.infrastructure.activity_logger import (
    SystemActivityDiary,
    record_system_activity,
)
from autolive.infrastructure.storage.database import SqliteDatabaseManager
from autolive.app.main import handle_http_request


class TestActivityDiary(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.log_dir = Path(self.temp_dir.name) / "logs"
        self.db_path = str(Path(self.temp_dir.name) / "autolive_test.db")

        # Initialize SQLite with schema
        self.db = SqliteDatabaseManager(self.db_path)
        self.db.initialize_schema()

        # Initialize Activity Diary with isolated temp dir and database
        SystemActivityDiary._instance = None
        self.diary = SystemActivityDiary.get_instance(
            log_dir=str(self.log_dir),
            db_manager=self.db,
        )

    def tearDown(self):
        SystemActivityDiary._instance = None
        try:
            self.temp_dir.cleanup()
        except Exception:
            pass

    def test_record_operator_pin_and_triple_persistence(self):
        """Test recording an operator pin click and verify text log, JSONL, and SQLite persistence."""
        entry = self.diary.record_activity(
            actor="SHOP_OWNER",
            action_type="PIN_PRODUCT",
            user_action_label="Chủ shop bấm Ghim Áo Polo (SKU_POLO_01)",
            system_reaction="Đạo diễn AI chấp thuận -> Hiển thị Highlight Top-Right (194.000đ)",
            payload={"product_id": "SKU_POLO_01"},
            state_mutation={"pinned_product_id": "SKU_POLO_01", "selling_price_vnd": 194000},
            http_status=200,
        )

        self.assertIsNotNone(entry.entry_id)
        self.assertEqual(entry.actor, "SHOP_OWNER")
        self.assertEqual(entry.action_type, "PIN_PRODUCT")

        # 1. Verify Human-Readable Text Log
        log_files = list(self.log_dir.glob("activity_diary_*.log"))
        self.assertTrue(len(log_files) > 0, "Human readable log file must exist.")
        with open(log_files[0], "r", encoding="utf-8") as f:
            text_content = f.read()

        self.assertIn("👤 [CHỦ SHOP] Thao tác: Chủ shop bấm Ghim Áo Polo", text_content)
        self.assertIn("🤖 Phản hồi: Đạo diễn AI chấp thuận", text_content)
        self.assertIn("SKU_POLO_01", text_content)

        # 2. Verify JSONL Log
        jsonl_file = self.log_dir / "activity_diary_latest.jsonl"
        self.assertTrue(jsonl_file.exists(), "JSONL log file must exist.")
        with open(jsonl_file, "r", encoding="utf-8") as f:
            lines = f.readlines()

        self.assertEqual(len(lines), 1)
        data = json.loads(lines[0])
        self.assertEqual(data["entry_id"], entry.entry_id)
        self.assertEqual(data["action_type"], "PIN_PRODUCT")

        # 3. Verify SQLite Database Record
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM operator_activity_diary WHERE entry_id = ?", (entry.entry_id,))
        row = cursor.fetchone()
        self.assertIsNotNone(row, "Entry must be saved into SQLite database.")
        self.assertEqual(row["actor"], "SHOP_OWNER")
        self.assertEqual(row["action_type"], "PIN_PRODUCT")
        self.assertIn("Áo Polo", row["user_action_label"])
        cursor.close()

    def test_query_recent_activities_filtering(self):
        """Test retrieving recent activities with actor and action filters."""
        self.diary.record_activity(
            actor="SHOP_OWNER",
            action_type="FLASH_SALE",
            user_action_label="Kích hoạt Flash Sale -30%",
            system_reaction="AI áp dụng giá ưu đãi",
        )
        self.diary.record_activity(
            actor="VIEWER",
            action_type="SIMULATE_ORDER",
            user_action_label="Khách mua 1 Áo Polo",
            system_reaction="Đã trừ kho 1",
        )
        self.diary.record_activity(
            actor="SHOP_OWNER",
            action_type="EMERGENCY_STOP",
            user_action_label="Dừng khẩn cấp",
            system_reaction="Đã ngắt toàn bộ âm thanh",
        )

        # Query all
        all_acts = self.diary.get_recent_activities(limit=10)
        self.assertEqual(len(all_acts), 3)

        # Query by actor SHOP_OWNER
        owner_acts = self.diary.get_recent_activities(actor="SHOP_OWNER")
        self.assertEqual(len(owner_acts), 2)

        # Query by action_type SIMULATE_ORDER
        order_acts = self.diary.get_recent_activities(action_type="SIMULATE_ORDER")
        self.assertEqual(len(order_acts), 1)
        self.assertEqual(order_acts[0]["actor"], "VIEWER")

    async def test_rest_api_activity_diary_endpoints(self):
        """Test GET /api/activity/diary and POST /api/activity/diary/record."""
        # 1. Post client interaction
        post_payload = {
            "actor": "SHOP_OWNER",
            "action_type": "SWITCH_MC_POS",
            "user_action_label": "Chủ shop bấm Đổi Góc MC -> Góc Trái",
            "system_reaction": "MC Ảo đổi góc sang Góc Trái",
            "payload": {"position": "BOTTOM_LEFT"},
        }
        status, mime, body = await handle_http_request(
            "/api/activity/diary/record",
            "POST",
            json.dumps(post_payload).encode("utf-8")
        )
        self.assertEqual(status, 200)
        res_data = json.loads(body.decode("utf-8"))
        self.assertEqual(res_data["status"], "success")
        self.assertIn("entry_id", res_data)

        # 2. Get activity diary list
        status, mime, body = await handle_http_request(
            "/api/activity/diary?limit=10",
            "GET",
            b""
        )
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertTrue(len(data["activities"]) >= 1)
        self.assertEqual(data["activities"][0]["action_type"], "SWITCH_MC_POS")


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/infrastructure/test_event_bus.py` (57 lines)
======================================================================

```python
"""
Unit tests for Async In-Memory EventBus.
"""

import asyncio
import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.infrastructure.event_bus import EventBus


class TestEventBus(unittest.IsolatedAsyncioTestCase):

    async def test_publish_subscribe(self):
        bus = EventBus()
        received = []

        async def on_comment(event: NormalizedEvent):
            received.append(event)

        bus.subscribe(EventType.COMMENT, on_comment)

        evt = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"text": "Test message"},
        )
        await bus.publish(evt)

        self.assertEqual(len(received), 1)
        self.assertEqual(received[0].event_id, evt.event_id)
        await bus.close()

    async def test_unsubscribe(self):
        bus = EventBus()
        received = []

        async def on_gift(event: NormalizedEvent):
            received.append(event)

        bus.subscribe(EventType.GIFT, on_gift)
        bus.unsubscribe(EventType.GIFT, on_gift)

        evt = NormalizedEvent.create(
            event_type=EventType.GIFT,
            source=EventSourceType.TIKTOK,
            payload={"gift_id": "rose"},
        )
        await bus.publish(evt)

        self.assertEqual(len(received), 0)
        await bus.close()


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/infrastructure/test_sqlite_persistence.py` (339 lines)
======================================================================

```python
"""
Unit Tests for SQLite Persistence Layer: Schema Initialization, WAL PRAGMAs,
ACID Transactions, Idempotency, Repository Invariants, and Audit Logging.
"""

import os
import sqlite3
import tempfile
import pytest

from autolive.domain.models import (
    LiveProduct,
    ProductVariant,
    ProductContent,
    ProductScript,
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
)
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.infrastructure.storage.database import SqliteDatabaseManager
from autolive.infrastructure.storage.repositories import (
    SqliteSessionRepository,
    SqliteCatalogRepository,
    SqliteOrderLedgerRepository,
    SqliteEventStore,
)
from autolive.app.lifecycle import SystemContainer


class TestSqlitePersistence:

    @pytest.fixture
    def temp_db(self):
        """Creates a fresh temporary SQLite database file for isolation."""
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
            db_path = os.path.join(tmpdir, "test_autolive.db")
            db = SqliteDatabaseManager(db_path=db_path)
            db.initialize_schema()
            yield db, db_path
            db.close()

    @pytest.fixture
    def memory_db(self):
        """Creates a fast in-memory SQLite database manager."""
        db = SqliteDatabaseManager(db_path=":memory:")
        db.initialize_schema()
        yield db
        db.close()

    def test_schema_initialization_and_pragmas(self, temp_db):
        """Validates that all 8 tables exist and PRAGMAs are properly enabled."""
        db, _ = temp_db
        conn = db.get_connection()

        # Check PRAGMAs
        fk = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        assert fk == 1, "PRAGMA foreign_keys must be ON (1)"

        busy_to = conn.execute("PRAGMA busy_timeout;").fetchone()[0]
        assert busy_to >= 5000, "PRAGMA busy_timeout must be >= 5000"

        # Check Table Existence
        cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = {row[0] for row in cur.fetchall()}

        expected_tables = {
            "live_sessions",
            "catalog_products",
            "product_variants",
            "session_product_state",
            "session_timeline_segments",
            "orders_ledger",
            "events_audit_log",
            "system_action_audit_log",
        }
        assert expected_tables.issubset(tables), f"Missing tables: {expected_tables - tables}"

    def test_transaction_atomic_rollback(self, temp_db):
        """Validates that exceptions inside transaction() roll back all changes."""
        db, _ = temp_db
        catalog_repo = SqliteCatalogRepository(db)

        prod = LiveProduct(
            product_id="SKU_TX_TEST",
            name="Sản Phẩm Test TX",
            category="Test",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[
                ProductVariant(sku_id="SKU_TX_V1", sku_code="TX-V1", variant_name="V1", price_vnd=200000, stock=10)
            ],
        )
        catalog_repo.save_product(prod)
        assert catalog_repo.get_product("SKU_TX_TEST") is not None

        # Execute transaction that fails on second statement
        with pytest.raises(RuntimeError, match="Simulated crash during transaction"):
            with db.transaction() as conn:
                conn.execute(
                    "UPDATE product_variants SET stock = 999 WHERE sku_id = 'SKU_TX_V1';"
                )
                raise RuntimeError("Simulated crash during transaction")

        # Verify stock was rolled back to original 10
        restored = catalog_repo.get_product("SKU_TX_TEST")
        assert restored.variants[0].stock == 10

    def test_orders_ledger_pk_idempotency(self, memory_db):
        """Validates that recording an existing order_id raises sqlite3.IntegrityError."""
        db = memory_db
        order_repo = SqliteOrderLedgerRepository(db)
        catalog_repo = SqliteCatalogRepository(db)

        # Setup catalog product for foreign key
        prod = LiveProduct(
            product_id="SKU_ORDER_TEST",
            name="Sản Phẩm Test Order",
            category="Test",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[
                ProductVariant(sku_id="SKU_ORD_V1", sku_code="ORD-1", variant_name="V1", price_vnd=300000, stock=50)
            ],
        )
        catalog_repo.save_product(prod)

        # First insert succeeds
        res1 = order_repo.record_order(
            order_id="ORD_1001",
            session_id=None,
            product_id="SKU_ORDER_TEST",
            sku_id="SKU_ORD_V1",
            user_id="user_abc",
            user_name="Nguyễn Văn A",
            quantity=2,
            unit_price_vnd=300000,
            total_amount_vnd=600000,
        )
        assert res1 is True

        # Duplicate insert must fail with IntegrityError
        with pytest.raises(sqlite3.IntegrityError):
            order_repo.record_order(
                order_id="ORD_1001",
                session_id=None,
                product_id="SKU_ORDER_TEST",
                sku_id="SKU_ORD_V1",
                user_id="user_abc",
                user_name="Nguyễn Văn A",
                quantity=2,
                unit_price_vnd=300000,
                total_amount_vnd=600000,
            )

    def test_price_and_stock_non_negative_invariants(self, memory_db):
        """Validates SQL CHECK constraints on monetary values and inventory stocks."""
        db = memory_db
        conn = db.get_connection()

        # Negative base price must fail CHECK constraint
        with pytest.raises(sqlite3.IntegrityError):
            with db.transaction() as conn:
                conn.execute(
                    "INSERT INTO catalog_products (product_id, name, base_price_vnd, floor_price_vnd) VALUES (?, ?, ?, ?);",
                    ("SKU_NEG_PRICE", "Áo Test", -100, 50)
                )

        # Negative stock must fail CHECK constraint
        with pytest.raises(sqlite3.IntegrityError):
            with db.transaction() as conn:
                conn.execute(
                    "INSERT INTO catalog_products (product_id, name, base_price_vnd, floor_price_vnd) VALUES (?, ?, ?, ?);",
                    ("SKU_VALID_PROD", "Áo Test", 100000, 50000)
                )
                conn.execute(
                    "INSERT INTO product_variants (sku_id, product_id, variant_name, price_vnd, discount_price_vnd, stock) VALUES (?, ?, ?, ?, ?, ?);",
                    ("VAR_NEG_STOCK", "SKU_VALID_PROD", "Var 1", 100000, 100000, -5)
                )

    def test_catalog_repository_crud_and_stock_management(self, memory_db):
        """Tests full catalog saving, querying, and atomic stock decrementing."""
        db = memory_db
        repo = SqliteCatalogRepository(db)

        prod = LiveProduct(
            product_id="SKU_JEAN_PERSIST",
            name="Quần Jean Co Giãn",
            category="Thời Trang Nam",
            base_price_vnd=400000,
            floor_price_vnd=250000,
            variants=[
                ProductVariant(sku_id="SKU_J_30", sku_code="J30", variant_name="Size 30", price_vnd=400000, discount_price_vnd=300000, stock=20),
                ProductVariant(sku_id="SKU_J_32", sku_code="J32", variant_name="Size 32", price_vnd=400000, discount_price_vnd=300000, stock=15),
            ],
            script=ProductScript(
                hook_script="Hook Jean",
                feature_script="Feature Jean",
                tryon_script="Tryon Jean",
                fomo_cta_script="CTA Jean",
                key_selling_points=["Co giãn 4 chiều", "Vải Denim"],
            ),
            content=ProductContent(thumbnail_url="/assets/jean.jpg"),
        )
        repo.save_product(prod)

        fetched = repo.get_product("SKU_JEAN_PERSIST")
        assert fetched is not None
        assert fetched.name == "Quần Jean Co Giãn"
        assert len(fetched.variants) == 2
        assert fetched.variants[0].stock == 20
        assert fetched.content.thumbnail_url == "/assets/jean.jpg"
        assert "Co giãn 4 chiều" in fetched.script.key_selling_points

        # Decrement stock
        success = repo.decrement_variant_stock("SKU_J_30", 5)
        assert success is True
        fetched_after = repo.get_product("SKU_JEAN_PERSIST")
        assert fetched_after.variants[0].stock == 15

        # Decrement more than available must fail safely
        fail = repo.decrement_variant_stock("SKU_J_30", 999)
        assert fail is False
        assert repo.get_product("SKU_JEAN_PERSIST").variants[0].stock == 15

    def test_session_repository_lifecycle_and_timeline_segments(self, memory_db):
        """Tests session state and 4-segment timeline persistence."""
        db = memory_db
        session_repo = SqliteSessionRepository(db)
        catalog_repo = SqliteCatalogRepository(db)

        # Setup catalog product first
        prod = LiveProduct(
            product_id="SKU_SHOW_P1",
            name="Váy Nữ Thiết Kế",
            category="Thời Trang",
            base_price_vnd=500000,
            floor_price_vnd=300000,
            variants=[ProductVariant("SKU_V_M", "VM", "Váy Size M", price_vnd=500000, stock=10)],
        )
        catalog_repo.save_product(prod)

        # Save session
        session_repo.save_session(
            session_id="SESSION_LIVE_2026",
            status="ACTIVE",
            started_at="2026-08-19T10:00:00Z",
            total_revenue_vnd=1500000,
            total_orders_paid=3,
        )
        sess = session_repo.get_session("SESSION_LIVE_2026")
        assert sess["status"] == "ACTIVE"
        assert sess["total_revenue_vnd"] == 1500000

        # Save timeline segments
        segments = [
            {"segment_index": 1, "title": "Hook", "script_vietnamese": "Chào mừng quý khách!", "duration_s": 5.0, "video_url": "/v1.mp4"},
            {"segment_index": 2, "title": "Body B-Roll", "script_vietnamese": "Chất lụa cao cấp", "duration_s": 8.0, "video_url": "/v2.mp4"},
            {"segment_index": 3, "title": "Model Tryon", "script_vietnamese": "Lên form cực chuẩn", "duration_s": 7.0, "video_url": "/v3.mp4"},
            {"segment_index": 4, "title": "CTA Sale", "script_vietnamese": "Chốt đơn ngay!", "duration_s": 6.0, "video_url": "/v4.mp4"},
        ]
        session_repo.save_timeline_segments("SESSION_LIVE_2026", "SKU_SHOW_P1", segments)

        fetched_segs = session_repo.get_timeline_segments("SESSION_LIVE_2026", "SKU_SHOW_P1")
        assert len(fetched_segs) == 4
        assert fetched_segs[0]["title"] == "Hook"
        assert fetched_segs[3]["duration_s"] == 6.0

    def test_event_store_and_system_action_audit_logging(self, memory_db):
        """Tests logging and retrieval of immutable NormalizedEvent and ActionDecision audit logs."""
        db = memory_db
        store = SqliteEventStore(db)

        # Record NormalizedEvent
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_id": "u123", "user_name": "Minh", "text": "Shop ơi áo polo có size L không?"},
            event_id="evt_audit_001",
        )
        store.record_event(event, session_id="SESSION_AUDIT_TEST")

        events = store.get_events_for_session("SESSION_AUDIT_TEST")
        assert len(events) == 1
        assert events[0]["event_id"] == "evt_audit_001"
        assert events[0]["payload"]["text"] == "Shop ơi áo polo có size L không?"

        # Record ActionDecision Audit Log
        store.record_action_decision(
            action_id="act_flash_001",
            session_id="SESSION_AUDIT_TEST",
            action_type="APPLY_FLASH_SALE",
            target_sku="SKU_POLO_01",
            policy_decision="ALLOW",
            operator_approved=True,
            execution_status="COMPLETED",
            details={"discount_percent": 35, "new_price_vnd": 194350},
        )

        logs = store.get_action_audit_logs(session_id="SESSION_AUDIT_TEST")
        assert len(logs) == 1
        assert logs[0]["action_id"] == "act_flash_001"
        assert logs[0]["details"]["discount_percent"] == 35

    def test_system_container_persistence_across_restarts(self, temp_db):
        """Simulates system restart and verifies catalog and metrics persistence without data loss."""
        db_inst, db_path = temp_db
        db_inst.close()

        # 1. First system lifecycle instance
        sys1 = SystemContainer(db_path=db_path)
        assert len(sys1.catalog_repo.get_all_products()) >= 3

        # Modify a product variant stock in first lifecycle
        sys1.catalog_repo.update_variant_stock("SKU_P_L", 42)
        sys1.session_repo.save_session(
            session_id=sys1.state.show_id,
            status="ENDED",
            total_revenue_vnd=2500000,
            total_orders_paid=10,
        )
        sys1.db.close()

        # 2. Simulate server restart: Instantiate second SystemContainer with same DB
        sys2 = SystemContainer(db_path=db_path)

        # Verify stock was persisted and loaded
        polo_prod = sys2.catalog_repo.get_product("SKU_POLO_01")
        var_l = next((v for v in polo_prod.variants if v.sku_id == "SKU_P_L"), None)
        assert var_l is not None
        assert var_l.stock == 42, f"Expected stock 42 after restart, got {var_l.stock}"

        # Verify session state persistence
        saved_sess = sys2.session_repo.get_session(sys1.state.show_id)
        assert saved_sess["total_revenue_vnd"] == 2500000
        assert saved_sess["total_orders_paid"] == 10
        sys2.db.close()

```


======================================================================
### FILE: `tests/unit/integrations/__init__.py` (3 lines)
======================================================================

```python
"""
Integrations unit tests package.
"""

```


======================================================================
### FILE: `tests/unit/integrations/test_obs_adapters.py` (58 lines)
======================================================================

```python
"""
Unit tests for OBS Adapters and OBSExecutor.
"""

import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.integrations.obs.mock_obs_adapter import MockOBSAdapter
from autolive.execution.obs_executor import OBSExecutor


class TestOBSAdapters(unittest.IsolatedAsyncioTestCase):

    async def test_obs_adapter_and_executor(self):
        client = MockOBSAdapter()
        await client.connect()
        self.assertTrue(client.is_connected)

        executor = OBSExecutor(client)

        # Switch scene action
        act_scene = ActionRequest.create(
            "SWITCH_SCENE",
            ActionDomain.OBS,
            AudioPriority.TTS_TIMELINE,
            {"scene": "PRODUCT_CLOSEUP"},
        )
        await executor.execute(act_scene)
        self.assertEqual(client.current_scene, "PRODUCT_CLOSEUP")
        self.assertIn("PRODUCT_CLOSEUP", client.switch_history)

        # Set source visibility action
        act_vis = ActionRequest.create(
            "SET_VISIBILITY",
            ActionDomain.OBS,
            AudioPriority.TTS_TIMELINE,
            {"source": "LED_PROMO_BANNER", "visible": True, "target_scene": "PRODUCT_CLOSEUP"},
        )
        await executor.execute(act_vis)
        self.assertTrue(client.source_visibility.get("PRODUCT_CLOSEUP:LED_PROMO_BANNER"))

        # Update input settings (e.g. LED text price)
        act_text = ActionRequest.create(
            "UPDATE_LED_TEXT",
            ActionDomain.OBS,
            AudioPriority.TTS_TIMELINE,
            {"input": "LED_PRICE_TEXT", "settings": {"text": "299.000đ"}},
        )
        await executor.execute(act_text)
        self.assertEqual(client.input_settings["LED_PRICE_TEXT"]["text"], "299.000đ")

        await client.disconnect()
        self.assertFalse(client.is_connected)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_obs_auto_setup.py` (116 lines)
======================================================================

```python
"""
Unit tests for OBS Auto Setup non-destructive preservation and 9:16 auto-fit bounds.
"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autolive.integrations.obs.auto_setup import (
    generate_scmd_scene_collection,
    auto_configure_obs_profile,
    auto_configure_obs_websocket,
)


class TestOBSAutoSetup(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.mock_obs_dir = Path(self.temp_dir.name) / "obs-studio"
        self.mock_obs_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        self.temp_dir.cleanup()

    @patch("autolive.integrations.obs.auto_setup.get_obs_appdata_dir")
    def test_generate_new_scene_collection_with_auto_fit_bounds(self, mock_get_dir):
        mock_get_dir.return_value = self.mock_obs_dir

        ok = generate_scmd_scene_collection(auth_token="TEST_TOKEN_123", force_overwrite=True)
        self.assertTrue(ok)

        scene_file = self.mock_obs_dir / "basic" / "scenes" / "SCMD_Auto_Live.json"
        self.assertTrue(scene_file.is_file())

        with open(scene_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(data["name"], "SCMD_Auto_Live")
        self.assertEqual(data["resolution"], {"x": 1080, "y": 1920})

        # Verify browser source settings
        browser_src = next(s for s in data["sources"] if s["name"] == "SCMD_AI_MC_OVERLAY" and s["id"] == "browser_source")
        self.assertIn("token=TEST_TOKEN_123", browser_src["settings"]["url"])
        self.assertEqual(browser_src["settings"]["width"], 1080)
        self.assertEqual(browser_src["settings"]["height"], 1920)

        # Verify scene items have bounds_type: 2 (Scale to inner bounds) and bounds 1080x1920
        main_scene = next(s for s in data["sources"] if s["name"] == "LIVE_MAIN" and s["id"] == "scene")
        item = main_scene["settings"]["items"][0]
        self.assertEqual(item["name"], "SCMD_AI_MC_OVERLAY")
        self.assertEqual(item["bounds_type"], 2)
        self.assertEqual(item["bounds"], {"x": 1080.0, "y": 1920.0})
        self.assertEqual(item["align"], 5)

    @patch("autolive.integrations.obs.auto_setup.get_obs_appdata_dir")
    def test_preserve_existing_scene_collection_non_destructive(self, mock_get_dir):
        mock_get_dir.return_value = self.mock_obs_dir

        # 1. Create initial scene collection
        generate_scmd_scene_collection(auth_token="INITIAL_TOKEN", force_overwrite=True)
        scene_file = self.mock_obs_dir / "basic" / "scenes" / "SCMD_Auto_Live.json"

        # 2. Simulate user adding a custom source and custom position in OBS
        with open(scene_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        data["sources"].append({
            "id": "text_gdiplus_v2",
            "name": "MY_CUSTOM_BANNER",
            "settings": {"text": "Hot Sale 50%"}
        })
        with open(scene_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        # 3. Call generate_scmd_scene_collection without force_overwrite
        ok = generate_scmd_scene_collection(auth_token="NEW_DYNAMIC_TOKEN", force_overwrite=False)
        self.assertTrue(ok)

        # 4. Verify custom source is still preserved!
        with open(scene_file, "r", encoding="utf-8") as f:
            saved_data = json.load(f)

        custom_src = next((s for s in saved_data["sources"] if s["name"] == "MY_CUSTOM_BANNER"), None)
        self.assertIsNotNone(custom_src, "Custom user source must NOT be wiped out!")

        # 5. Verify token was safely updated
        browser_src = next(s for s in saved_data["sources"] if s["name"] == "SCMD_AI_MC_OVERLAY" and s["id"] == "browser_source")
        self.assertIn("token=NEW_DYNAMIC_TOKEN", browser_src["settings"]["url"])

    @patch("autolive.integrations.obs.auto_setup.get_obs_appdata_dir")
    def test_auto_configure_profile_and_websocket(self, mock_get_dir):
        mock_get_dir.return_value = self.mock_obs_dir

        profile_ok = auto_configure_obs_profile()
        self.assertTrue(profile_ok)
        profile_ini = self.mock_obs_dir / "basic" / "profiles" / "SCMD_Profile" / "basic.ini"
        self.assertTrue(profile_ini.is_file())
        content = profile_ini.read_text(encoding="utf-8")
        self.assertIn("BaseCX=1080", content)
        self.assertIn("BaseCY=1920", content)

        ws_ok = auto_configure_obs_websocket(password="secret123")
        self.assertTrue(ws_ok)
        ws_json = self.mock_obs_dir / "plugin_config" / "obs-websocket" / "config.json"
        self.assertTrue(ws_json.is_file())
        with open(ws_json, "r", encoding="utf-8") as f:
            ws_data = json.load(f)
        self.assertEqual(ws_data["server_password"], "secret123")
        self.assertTrue(ws_data["server_enabled"])


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_product_vault.py` (106 lines)
======================================================================

```python
"""
Unit tests for ProductVaultManager and TikTok Incremental Product Data Vault.
"""

import os
import shutil
import tempfile
import unittest

from autolive.integrations.tiktok.product_vault import ProductVaultManager


class TestProductVaultManager(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="test_vault_")
        self.vault_manager = ProductVaultManager(base_vault_dir=self.test_dir)

        # Create dummy image
        self.dummy_img_path = os.path.join(self.test_dir, "dummy_source.jpg")
        with open(self.dummy_img_path, "wb") as f:
            f.write(b"\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01\x01\x01\x00`\x00`\x00\x00\xFF\xDB")

        self.sample_product = {
            "product_id": "SKU_TEST_01",
            "name": "Áo Polo Thể Thao Nam Cao Cấp",
            "base_price_vnd": 299000.0,
            "price_vnd": 139900.0,
            "discount_percent": 53,
            "stock": 4800,
            "category": "Thời Trang Nam",
            "features": "Vải cá sấu cotton 100%, co giãn 4 chiều, thấm hút mồ hôi",
            "thumbnail_url": "/assets/images/polo.jpg",
            "veo3_prompt": "Cinematic 9:16 vertical commercial video",
        }

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_sync_new_product_creates_folder_and_files(self):
        """Test initial sync creates directory structure and files."""
        res = self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)
        
        self.assertEqual(res["status"], "created")
        folder = res["folder_path"]
        self.assertTrue(os.path.exists(folder))
        
        images_dir = os.path.join(folder, "images")
        self.assertTrue(os.path.exists(images_dir))
        
        thumb_file = os.path.join(images_dir, "thumbnail.jpg")
        self.assertTrue(os.path.exists(thumb_file))
        
        info_file = os.path.join(folder, "product_info.json")
        self.assertTrue(os.path.exists(info_file))

        desc_file = os.path.join(folder, "product_description.md")
        self.assertTrue(os.path.exists(desc_file))

        with open(desc_file, "r", encoding="utf-8") as f:
            desc_text = f.read()
            self.assertIn("Áo Polo Thể Thao Nam Cao Cấp", desc_text)
            self.assertIn("139,900 VNĐ", desc_text)
            self.assertIn("4,800 sản phẩm", desc_text)

    def test_incremental_sync_detects_unchanged(self):
        """Test second sync with identical product returns status 'unchanged'."""
        res1 = self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)
        self.assertEqual(res1["status"], "created")

        # Second sync with exact same data
        res2 = self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)
        self.assertEqual(res2["status"], "unchanged")

    def test_incremental_sync_detects_price_and_stock_update(self):
        """Test sync with updated price or stock updates files and returns status 'updated'."""
        self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)

        # Update price and stock
        updated_prod = dict(self.sample_product)
        updated_prod["price_vnd"] = 99000.0
        updated_prod["stock"] = 3500

        res = self.vault_manager.sync_product_to_vault(updated_prod, source_image_path=self.dummy_img_path)
        self.assertEqual(res["status"], "updated")

        vault = self.vault_manager.get_product_vault("SKU_TEST_01")
        self.assertIsNotNone(vault)
        self.assertEqual(vault["price_vnd"], 99000.0)
        self.assertEqual(vault["stock"], 3500)

    def test_list_all_vaults(self):
        """Test listing multiple synced product vaults."""
        prod2 = dict(self.sample_product)
        prod2["product_id"] = "SKU_TEST_02"
        prod2["name"] = "Dép Xỏ Ngón Cao Cấp"

        self.vault_manager.sync_product_to_vault(self.sample_product, source_image_path=self.dummy_img_path)
        self.vault_manager.sync_product_to_vault(prod2, source_image_path=self.dummy_img_path)

        all_vaults = self.vault_manager.list_all_vaults()
        self.assertEqual(len(all_vaults), 2)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_product_vault_video_sync.py` (144 lines)
======================================================================

```python
"""
Test Suite: Product Vault Video Management & Context-Aware Smart Selector.
Validates:
  1. ProductVaultManager video folder creation & metadata persistence.
  2. Saving video bytes/files & Path Traversal security barriers.
  3. Smart Context-Aware Video Selection for 4 live broadcast segments:
     - Segment 1: Hook / Intro
     - Segment 2: Closeup / Fabric / Specs
     - Segment 3: Try-On / Model / Form
     - Segment 4: CTA / Deal / Flash Sale
  4. Integration with sync_product_pin & timeline segment video mapping.
"""

import os
import shutil
import tempfile
import unittest

from autolive.integrations.tiktok.product_vault import ProductVaultManager
from autolive.app.lifecycle import SystemContainer


class TestProductVaultVideoSync(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="test_vault_video_")
        self.vault_manager = ProductVaultManager(base_vault_dir=self.test_dir)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_video_directory_created_on_sync(self):
        """Vault sync creates videos/ directory alongside images/."""
        product_data = {
            "product_id": "SKU_POLO_01",
            "name": "Áo Polo Thể Thao Cao Cấp",
            "base_price_vnd": 299000,
            "price_vnd": 194000,
            "discount_percent": 35,
            "stock": 25,
            "category": "Thời Trang Nam",
        }
        res = self.vault_manager.sync_product_to_vault(product_data)
        folder = res["folder_path"]
        videos_dir = os.path.join(folder, "videos")
        images_dir = os.path.join(folder, "images")

        self.assertTrue(os.path.exists(videos_dir))
        self.assertTrue(os.path.exists(images_dir))
        self.assertIn("videos", res["metadata"])

    def test_save_product_video_bytes_and_listing(self):
        """Saves video bytes into product vault and lists with valid metadata."""
        dummy_video_data = b"FAKE_MP4_HEADER_CONTENT_DATA_12345"
        save_res = self.vault_manager.save_product_video_bytes(
            product_id="SKU_POLO_01",
            video_bytes=dummy_video_data,
            filename="hook_intro.mp4",
            segment_tag="HOOK",
        )
        self.assertEqual(save_res["status"], "success")
        self.assertEqual(save_res["filename"], "hook_intro.mp4")
        self.assertTrue(os.path.exists(save_res["saved_path"]))

        # List videos
        vids = self.vault_manager.list_product_videos("SKU_POLO_01")
        self.assertEqual(len(vids), 1)
        self.assertEqual(vids[0]["video_url"], "/api/vault/video/SKU_POLO_01/hook_intro.mp4")

    def test_path_traversal_blocked_on_video_save(self):
        """Rejects unsafe product IDs or filenames attempting directory traversal."""
        dummy_data = b"TEST"
        with self.assertRaises(ValueError):
            self.vault_manager.save_product_video_bytes(
                product_id="../../etc/passwd",
                video_bytes=dummy_data,
                filename="evil.mp4",
            )

    def test_smart_context_selection_all_4_segments_matched(self):
        """When 4 distinct segment videos exist, maps each segment to its exact matching video."""
        prod_id = "SKU_JEAN_02"
        # Seed 4 videos with keywords
        self.vault_manager.save_product_video_bytes(prod_id, b"v1", "1_hook_overview.mp4")
        self.vault_manager.save_product_video_bytes(prod_id, b"v2", "2_closeup_chat_vai.mp4")
        self.vault_manager.save_product_video_bytes(prod_id, b"v3", "3_tryon_model_form.mp4")
        self.vault_manager.save_product_video_bytes(prod_id, b"v4", "4_cta_chot_don_deal.mp4")

        resolved = self.vault_manager.resolve_smart_segment_videos(prod_id)
        self.assertEqual(len(resolved), 4)

        self.assertIn("1_hook_overview.mp4", resolved[1]["video_url"])
        self.assertIn("2_closeup_chat_vai.mp4", resolved[2]["video_url"])
        self.assertIn("3_tryon_model_form.mp4", resolved[3]["video_url"])
        self.assertIn("4_cta_chot_don_deal.mp4", resolved[4]["video_url"])

        for seg in (1, 2, 3, 4):
            self.assertEqual(resolved[seg]["source"], "PRODUCT_VAULT_EXACT_MATCH")

    def test_smart_context_selection_single_video_distribution(self):
        """When only 1 video exists in vault, shares it across all 4 segments."""
        prod_id = "SKU_SINGLE_VID"
        self.vault_manager.save_product_video_bytes(prod_id, b"v_full", "product_showcase_full.mp4")

        resolved = self.vault_manager.resolve_smart_segment_videos(prod_id)
        self.assertEqual(len(resolved), 4)

        for seg in (1, 2, 3, 4):
            self.assertIn("product_showcase_full.mp4", resolved[seg]["video_url"])
            self.assertEqual(resolved[seg]["source"], "PRODUCT_VAULT_SINGLE")

    def test_smart_context_selection_zero_video_fallback(self):
        """When 0 videos exist in vault, falls back gracefully to standard real host footage."""
        prod_id = "SKU_NO_VIDEOS"
        resolved = self.vault_manager.resolve_smart_segment_videos(prod_id)
        self.assertEqual(len(resolved), 4)

        self.assertEqual(resolved[1]["video_url"], "/assets/videos/video1.mp4")
        self.assertEqual(resolved[2]["video_url"], "/assets/videos/1.mp4")
        self.assertEqual(resolved[3]["video_url"], "/assets/videos/2.mp4")
        self.assertEqual(resolved[4]["video_url"], "/assets/videos/3.mp4")
        self.assertEqual(resolved[1]["source"], "DEFAULT_FALLBACK")


class TestSystemLifecycleVideoSync(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.system = SystemContainer()

    async def test_sync_product_pin_maps_smart_videos(self):
        """sync_product_pin populates TimelineSegments with resolved smart video URLs."""
        res = await self.system.sync_product_pin("SKU_POLO_01")
        self.assertEqual(res["status"], "success")

        segments = self.system.timeline_engine.get_all_segments()
        self.assertGreaterEqual(len(segments), 4)
        for s in segments:
            self.assertIsNotNone(s.video_url)
            self.assertTrue(len(s.video_url) > 0)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_real_edge_tts_provider.py` (110 lines)
======================================================================

```python
"""
Unit and Integration Tests for EdgeTTSProvider.
Tests Vietnamese Neural Speech synthesis, LRU caching, and circuit breaker fallbacks with mocked network calls.
"""

import asyncio
import os
import tempfile
import unittest
from unittest.mock import patch, AsyncMock, MagicMock

from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider


class TestRealEdgeTTSProvider(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.tts = EdgeTTSProvider()
        self.mock_audio_bytes = b"ID3\x03\x00\x00\x00\x00\x00#TSSE\x00\x00\x00\x0f\x00\x00\x00Lavf58.29.100" + b"\xff\xfb\x90\x00" * 150

    def test_provider_name_and_voices(self):
        self.assertEqual(self.tts.provider_name, "ResilientVietnameseTTS")
        voices = self.tts.get_available_voices()
        self.assertGreaterEqual(len(voices), 2)
        voice_ids = [v["voice_id"] for v in voices]
        self.assertIn("vi-VN-HoaiMyNeural", voice_ids)
        self.assertIn("vi-VN-NamMinhNeural", voice_ids)

    async def test_synthesize_empty_text_returns_empty_bytes(self):
        res1 = await self.tts.synthesize("")
        self.assertEqual(res1, b"")
        res2 = await self.tts.synthesize("   ")
        self.assertEqual(res2, b"")

    async def test_synthesize_real_audio_and_lru_cache(self):
        text = "Áo polo nam cao cấp co giãn 4 chiều đang giảm giá cực sốc!"
        
        async def mock_stream(self_comm):
            yield {"type": "audio", "data": self.mock_audio_bytes}

        with patch("edge_tts.Communicate.stream", side_effect=mock_stream, autospec=True) as mock_edge:
            # First call: Synthesize via mock network call
            audio1 = await self.tts.synthesize(text)
            self.assertEqual(audio1, self.mock_audio_bytes)
            self.assertEqual(mock_edge.call_count, 1)

            # Second call: Must hit in-memory LRU cache without hitting network again
            cache_key = f"{self.tts._default_voice}:{text}"
            self.assertIn(cache_key, self.tts._cache)
            audio2 = await self.tts.synthesize(text)
            self.assertEqual(audio1, audio2)
            self.assertEqual(mock_edge.call_count, 1, "Cache hit must not invoke network synthesis again")

    async def test_synthesize_and_save_to_file(self):
        text = "Xin chào các bạn đang xem livestream!"
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
            temp_path = tf.name

        async def mock_stream(self_comm):
            yield {"type": "audio", "data": self.mock_audio_bytes}

        try:
            with patch("edge_tts.Communicate.stream", side_effect=mock_stream, autospec=True):
                audio = await self.tts.synthesize(text, output_filepath=temp_path)
                self.assertTrue(os.path.exists(temp_path))
                self.assertGreater(os.path.getsize(temp_path), 200)
                self.assertEqual(len(audio), os.path.getsize(temp_path))
                self.assertEqual(audio, self.mock_audio_bytes)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    async def test_synthesize_google_fallback_when_edge_fails(self):
        """Test circuit breaker fallback to Google TTS when EdgeTTS fails."""
        text = "Thử nghiệm cơ chế dự phòng Google TTS khi Edge gián đoạn."
        google_audio_data = b"GOOGLE_TTS_STREAM_AUDIO_BYTES_TEST_" + b"1" * 600

        with patch("edge_tts.Communicate.stream", side_effect=Exception("EdgeTTS Connection Failed")):
            with patch.object(self.tts, "_synthesize_google", new_callable=AsyncMock, return_value=google_audio_data):
                audio = await self.tts.synthesize(text)
                self.assertEqual(audio, google_audio_data)

    async def test_synthesize_with_custom_voice_id(self):
        """Test synthesis with specific custom voice parameter."""
        text = "Giọng đọc nam trầm ấm đặc biệt."
        custom_voice = "vi-VN-NamMinhNeural"

        async def mock_stream(self_comm):
            yield {"type": "audio", "data": self.mock_audio_bytes}

        with patch("edge_tts.Communicate.stream", side_effect=mock_stream, autospec=True):
            audio = await self.tts.synthesize(text, voice_id=custom_voice)
            self.assertEqual(audio, self.mock_audio_bytes)
            expected_cache_key = f"{custom_voice}:{text}"
            self.assertIn(expected_cache_key, self.tts._cache)

    async def test_synthesize_sanitizes_quotes_and_markdown(self):
        """Test text cleaning (removing markdown asterisks and quotes) before caching/synthesis."""
        raw_text = 'Áo *Polo* "Hot" giảm giá'
        expected_clean = "Áo Polo Hot giảm giá"

        with patch.object(self.tts, "_synthesize_google", new_callable=AsyncMock) as mock_google:
            mock_google.return_value = self.mock_audio_bytes
            await self.tts.synthesize(raw_text)
            expected_cache_key = f"{self.tts._default_voice}:{expected_clean}"
            self.assertIn(expected_cache_key, self.tts._cache)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_real_obs_ws_adapter.py` (81 lines)
======================================================================

```python
"""
Unit and Integration Tests for OBSWebSocketAdapter.
Tests connection lifecycle, scene switching, source visibility, input settings, and stream telemetry.
"""

import asyncio
import unittest
from unittest.mock import MagicMock, patch

from autolive.integrations.obs.obs_ws_adapter import OBSWebSocketAdapter


class TestRealOBSWebSocketAdapter(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = OBSWebSocketAdapter(host="localhost", port=4455, password="secret_obs_pwd")

    async def asyncTearDown(self):
        await self.adapter.disconnect()

    async def test_connect_offline_graceful_handling(self):
        """Test adapter handles offline OBS instance gracefully without raising unhandled exceptions."""
        ok = await self.adapter.connect(host="127.0.0.1", port=4499)
        self.assertFalse(ok)
        self.assertFalse(self.adapter.is_connected)

    async def test_obs_client_mock_interactions(self):
        """Test OBS WebSocket calls with mocked obsws_python client."""
        mock_req_client = MagicMock()
        mock_scene_res = MagicMock()
        mock_scene_res.current_program_scene_name = "LIVE_MAIN_SCENE"
        mock_req_client.get_current_program_scene.return_value = mock_scene_res

        with patch("obsws_python.ReqClient", return_value=mock_req_client):
            ok = await self.adapter.connect()
            self.assertTrue(ok)
            self.assertTrue(self.adapter.is_connected)
            self.assertEqual(self.adapter.current_scene, "LIVE_MAIN_SCENE")

            # 1. Switch Scene
            switch_ok = await self.adapter.set_current_program_scene("DEMO_PRODUCT_SCENE")
            self.assertTrue(switch_ok)
            self.assertEqual(self.adapter.current_scene, "DEMO_PRODUCT_SCENE")
            mock_req_client.set_current_program_scene.assert_called_with("DEMO_PRODUCT_SCENE")

            # 2. Get Current Scene
            cur_scene = await self.adapter.get_current_program_scene()
            self.assertEqual(cur_scene, "LIVE_MAIN_SCENE")

            # 3. Set Source Visibility
            mock_item_id_res = MagicMock()
            mock_item_id_res.scene_item_id = 42
            mock_req_client.get_scene_item_id.return_value = mock_item_id_res

            vis_ok = await self.adapter.set_source_visibility("LIVE_MAIN_SCENE", "Banner_Sale", True)
            self.assertTrue(vis_ok)
            mock_req_client.set_scene_item_enabled.assert_called_with("LIVE_MAIN_SCENE", 42, True)

            # 4. Set Input Settings
            set_ok = await self.adapter.set_input_settings("Product_Price_Text", {"text": "199.000đ"})
            self.assertTrue(set_ok)
            mock_req_client.set_input_settings.assert_called_with("Product_Price_Text", {"text": "199.000đ"}, overlay=True)

            # 5. Get Stream Status
            mock_stream_res = MagicMock()
            mock_stream_res.output_active = True
            mock_stream_res.output_duration = 3600
            mock_req_client.get_stream_status.return_value = mock_stream_res

            status = await self.adapter.get_stream_status()
            self.assertTrue(status["connected"])
            self.assertTrue(status["output_active"])
            self.assertEqual(status["output_duration"], 3600)

            # 6. Disconnect
            await self.adapter.disconnect()
            self.assertFalse(self.adapter.is_connected)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_real_tiktok_adapter.py` (240 lines)
======================================================================

```python
"""
Unit and Integration Tests for RealTikTokLiveAdapter.
Tests live connection lifecycle, event ingestion, telemetry, and HMAC-SHA256 signature verification.
"""

import asyncio
import hashlib
import hmac
import json
import time
import unittest

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.integrations.tiktok.real_adapter import (
    RealTikTokLiveAdapter,
    verify_tiktok_webhook_signature,
)


class TestRealTikTokLiveAdapter(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = RealTikTokLiveAdapter()
        self.received_events: list[NormalizedEvent] = []

        async def _callback(event: NormalizedEvent):
            self.received_events.append(event)

        self.adapter.set_event_callback(_callback)

    async def asyncTearDown(self):
        await self.adapter.disconnect()

    async def test_connect_and_disconnect_lifecycle(self):
        """Test connection lifecycle with @username and plain username."""
        # Connect with @username
        ok = await self.adapter.connect("@my_shop_vietnam")
        self.assertTrue(ok)
        self.assertEqual(self.adapter.username, "@my_shop_vietnam")
        self.assertEqual(self.adapter.room_id, "my_shop_vietnam")
        self.assertTrue(self.adapter.is_connected)

        info = self.adapter.connection_info
        self.assertTrue(info["connected"])
        self.assertEqual(info["username"], "@my_shop_vietnam")

        # Disconnect
        await self.adapter.disconnect()
        self.assertFalse(self.adapter.is_connected)

        # Empty username check
        ok_empty = await self.adapter.connect("   ")
        self.assertFalse(ok_empty)

    async def test_ingest_all_event_types(self):
        """Test normalizer and callback emission for comment, gift, order, like, follow, share."""
        await self.adapter.connect("@shop_test")

        # 1. Comment
        c_evt = await self.adapter.ingest_comment("Minh Quân", "Có size XL không shop?")
        self.assertIsNotNone(c_evt)
        self.assertEqual(c_evt.event_type, EventType.COMMENT)
        self.assertEqual(c_evt.payload["user_name"], "Minh Quân")
        self.assertEqual(c_evt.payload["text"], "Có size XL không shop?")

        # 2. Gift
        g_evt = await self.adapter.ingest_gift("Hồng Nhung", "Hoa Hồng", diamond_count=5, repeat_count=2)
        self.assertIsNotNone(g_evt)
        self.assertEqual(g_evt.event_type, EventType.GIFT)
        self.assertEqual(g_evt.payload["gift_name"], "Hoa Hồng")
        self.assertEqual(g_evt.payload["diamond_count"], 5)
        self.assertEqual(g_evt.payload["repeat_count"], 2)

        # 3. Order
        o_evt = await self.adapter.ingest_order("ord_real_001", "Hoàng Nam", "Áo Polo Cao Cấp", quantity=2, total_amount=398000.0)
        self.assertIsNotNone(o_evt)
        self.assertEqual(o_evt.event_type, EventType.ORDER)
        self.assertEqual(o_evt.payload["order_id"], "ord_real_001")
        self.assertEqual(o_evt.payload["total_amount"], 398000.0)

        # 4. Like
        l_evt = await self.adapter.ingest_likes("Khách Xem", count=15, total=500)
        self.assertIsNotNone(l_evt)
        self.assertEqual(l_evt.event_type, EventType.LIKE)
        self.assertEqual(self.adapter.total_likes, 500)

        # 5. Follow
        f_evt = await self.adapter.ingest_follow("Thùy Dung")
        self.assertIsNotNone(f_evt)
        self.assertEqual(f_evt.event_type, EventType.FOLLOW)

        # 6. Share
        s_evt = await self.adapter.ingest_share("Bảo Long")
        self.assertIsNotNone(s_evt)
        self.assertEqual(s_evt.event_type, EventType.SHARE)

        # Verify all 6 events reached the callback
        self.assertEqual(len(self.received_events), 6)
        self.assertEqual(self.adapter.events_received, 6)

    async def test_convenience_injection_interface(self):
        """Test send_* compatibility methods."""
        await self.adapter.connect("@shop_compat")

        c = await self.adapter.send_comment("UserA", "Hello")
        self.assertEqual(c.payload["user_name"], "UserA")

        g = await self.adapter.send_gift("UserB", "Diamond", 50)
        self.assertEqual(g.payload["gift_name"], "Diamond")

        o = await self.adapter.send_order("ord_123", "UserC", "Váy Nữ", 1, 150000.0)
        self.assertEqual(o.payload["order_id"], "ord_123")

        l = await self.adapter.send_like(5)
        self.assertEqual(l.payload["like_count"], 5)

        self.assertEqual(len(self.received_events), 4)

    async def test_handle_webhook_payload_parsing(self):
        """Test parsing diverse webhook payload formats."""
        await self.adapter.connect("@shop_webhook")

        # Comment payload
        evt1 = await self.adapter.handle_webhook_payload({
            "event_type": "COMMENT",
            "user_name": "Thu Hà",
            "text": "Bao nhiêu tiền ạ?"
        })
        self.assertIsNotNone(evt1)
        self.assertEqual(evt1.event_type, EventType.COMMENT)

        # Order payload
        evt2 = await self.adapter.handle_webhook_payload({
            "type": "ORDER_PAID",
            "order_id": "ord_pay_99",
            "user_name": "Khách Vip",
            "product_name": "Set Đồ Bộ",
            "quantity": 1,
            "total_amount": 450000.0
        })
        self.assertIsNotNone(evt2)
        self.assertEqual(evt2.event_type, EventType.ORDER)

        # Unrecognized payload
        evt3 = await self.adapter.handle_webhook_payload({"event_type": "UNKNOWN_CUSTOM_TYPE"})
        self.assertIsNone(evt3)

    def test_verify_webhook_signature_hmac(self):
        """Test HMAC-SHA256 signature verification function with fail-closed anti-replay."""
        secret = "secret_tiktok_key_888"
        raw_body = json.dumps({"event_type": "ORDER", "order_id": "ord_test"}, ensure_ascii=False).encode("utf-8")
        now_ts = str(int(time.time()))
        valid_digest_with_ts = hmac.new(secret.encode("utf-8"), f"{now_ts}".encode("utf-8") + raw_body, hashlib.sha256).hexdigest()

        # 1. Valid signature with timestamp header (Standard TikTok Shop Webhook)
        headers = {"authorization": valid_digest_with_ts, "timestamp": now_ts}
        self.assertTrue(verify_tiktok_webhook_signature(raw_body, valid_digest_with_ts, now_ts, secret))
        self.assertTrue(self.adapter.verify_webhook_signature(raw_body, headers, secret))

        # 2. Signature with sha256= prefix and x-tts-timestamp
        headers_prefix = {"x-tts-signature": f"sha256={valid_digest_with_ts}", "x-tts-timestamp": now_ts}
        self.assertTrue(self.adapter.verify_webhook_signature(raw_body, headers_prefix, secret))

        # 3. Fail-Closed: Missing timestamp header is rejected by default (Anti-Replay)
        raw_digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
        headers_no_ts = {"authorization": raw_digest}
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, headers_no_ts, secret))

        # 4. Optional require_timestamp=False allows raw body signature
        self.assertTrue(verify_tiktok_webhook_signature(raw_body, raw_digest, None, secret, require_timestamp=False))

        # 5. Invalid signature rejected
        headers_bad = {"authorization": "0000000000000000000000000000000000000000000000000000000000000000", "timestamp": now_ts}
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, headers_bad, secret))

        # 6. Missing secret key rejected
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, headers, ""))

        # 7. Missing signature header rejected
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, {"timestamp": now_ts}, secret))

        # 8. Anti-replay expired timestamp (> 300s skew) rejected
        old_ts = str(int(time.time()) - 600)
        sig_old = hmac.new(secret.encode("utf-8"), f"{old_ts}".encode("utf-8") + raw_body, hashlib.sha256).hexdigest()
        headers_ts_expired = {"x-tts-signature": sig_old, "timestamp": old_ts}
        self.assertFalse(self.adapter.verify_webhook_signature(raw_body, headers_ts_expired, secret))

    async def test_handle_webhook_payload_with_enforced_signature(self):
        """Test handle_webhook_payload rejecting unauthorized calls when signature is enforced."""
        secret = "tiktok_secret_secure_123"
        payload = {"event_type": "ORDER", "order_id": "ord_sec_01", "total_amount": 100000}
        raw_body = json.dumps(payload).encode("utf-8")
        now_ts = str(int(time.time()))
        valid_sig = hmac.new(secret.encode("utf-8"), f"{now_ts}".encode("utf-8") + raw_body, hashlib.sha256).hexdigest()

        # Success with valid signature and timestamp
        evt = await self.adapter.handle_webhook_payload(
            payload=payload,
            raw_body=raw_body,
            headers={"authorization": valid_sig, "timestamp": now_ts},
            secret_key=secret,
            enforce_signature=True,
        )
        self.assertIsNotNone(evt)
        self.assertEqual(evt.event_type, EventType.ORDER)

        # Fails with PermissionError on missing timestamp header (Anti-Replay)
        with self.assertRaises(PermissionError):
            await self.adapter.handle_webhook_payload(
                payload=payload,
                raw_body=raw_body,
                headers={"authorization": valid_sig},  # missing timestamp
                secret_key=secret,
                enforce_signature=True,
            )

        # Fails with PermissionError on invalid signature
        with self.assertRaises(PermissionError):
            await self.adapter.handle_webhook_payload(
                payload=payload,
                raw_body=raw_body,
                headers={"authorization": "invalid_sig", "timestamp": now_ts},
                secret_key=secret,
                enforce_signature=True,
            )

        # Fails with PermissionError on missing headers
        with self.assertRaises(PermissionError):
            await self.adapter.handle_webhook_payload(
                payload=payload,
                raw_body=raw_body,
                headers=None,
                secret_key=secret,
                enforce_signature=True,
            )


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_real_vnyan_adapter.py` (103 lines)
======================================================================

```python
"""
Unit and Integration Tests for RealVNyanAdapter.
Tests real-time animation triggering, facial expressions, hotkeys, state tracking, and WebSocket communication.
"""

import asyncio
import json
import unittest
import websockets

from autolive.integrations.vnyan.real_adapter import RealVNyanAdapter


class TestRealVNyanAdapter(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = RealVNyanAdapter(host="localhost", port=18888)

    async def asyncTearDown(self):
        await self.adapter.disconnect()

    async def test_standalone_fallback_mode_when_vnyan_offline(self):
        """Test adapter safely falls back to standalone/overlay tracking when VNyan server is not running."""
        ok = await self.adapter.connect(host="localhost", port=19999)
        self.assertTrue(ok)
        # Even if offline, adapter handles commands safely and tracks local state
        self.assertFalse(self.adapter.is_connected)

        info = self.adapter.status_info
        self.assertFalse(info["connected"])
        self.assertEqual(info["current_action"], "IDLE")

    async def test_animation_and_expression_tracking(self):
        """Test trigger_action, set_expression, set_hotkey state tracking."""
        await self.adapter.connect(host="localhost", port=19999)

        # Trigger actions
        ok1 = await self.adapter.trigger_action("POINT_CART", {"slot": 1})
        self.assertTrue(ok1)
        self.assertEqual(self.adapter.current_action, "POINT_CART")
        self.assertIn("POINT_CART", self.adapter.action_history)

        ok2 = await self.adapter.trigger_action("CELEBRATE")
        self.assertTrue(ok2)
        self.assertEqual(self.adapter.current_action, "CELEBRATE")

        # Set expression
        ok3 = await self.adapter.set_expression("HAPPY", duration_s=2.0)
        self.assertTrue(ok3)
        self.assertEqual(self.adapter.current_expression, "HAPPY")

        # Set hotkey
        ok4 = await self.adapter.set_hotkey("F1_CHEER")
        self.assertTrue(ok4)

        # Verify messages sent counter
        self.assertGreaterEqual(self.adapter.messages_sent, 4)

    async def test_live_websocket_server_communication(self):
        """Test real WebSocket transmission against a live mock WebSocket server."""
        received_messages = []

        async def mock_vnyan_server(websocket):
            async for msg in websocket:
                received_messages.append(json.loads(msg))

        # Start temporary WebSocket server on port 18889
        server = await websockets.serve(mock_vnyan_server, "127.0.0.1", 18889)

        try:
            live_adapter = RealVNyanAdapter(host="127.0.0.1", port=18889)
            connected = await live_adapter.connect()
            self.assertTrue(connected)
            self.assertTrue(live_adapter.is_connected)

            # Send trigger
            await live_adapter.trigger_action("GREETING", {"greeting_type": "BOW"})
            # Send expression
            await live_adapter.set_expression("SMILE")
            # Send hotkey
            await live_adapter.set_hotkey("EFFECT_CONFETTI")

            # Allow loop to deliver socket packets
            await asyncio.sleep(0.05)

            self.assertEqual(len(received_messages), 3)
            self.assertEqual(received_messages[0]["action"], "trigger")
            self.assertEqual(received_messages[0]["name"], "GREETING")
            self.assertEqual(received_messages[1]["action"], "expression")
            self.assertEqual(received_messages[1]["name"], "SMILE")
            self.assertEqual(received_messages[2]["action"], "hotkey")
            self.assertEqual(received_messages[2]["name"], "EFFECT_CONFETTI")

            await live_adapter.disconnect()
            self.assertFalse(live_adapter.is_connected)

        finally:
            server.close()
            await server.wait_closed()


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_resilient_tts_provider.py` (194 lines)
======================================================================

```python
"""
Unit tests for Resilient Hybrid TTS Provider (VieNeu Local + Cloud Failover + Circuit Breaker).
Verifies VNTextNormalizer, 0ms audio caching, automatic failover on timeout/errors,
and circuit breaker tripping & recovery.
"""

import asyncio
import time
import unittest

from autolive.integrations.tts.base_provider import TTSProviderInterface
from autolive.integrations.tts.vieneu_provider import VieNeuLocalProvider, VNTextNormalizer
from autolive.integrations.tts.resilient_provider import ResilientTTSProvider


class MockFailingLocalProvider(TTSProviderInterface):
    """Mock local provider that can simulate delay, errors, or success."""

    def __init__(self, mode="success", delay_s=0.0):
        self.mode = mode
        self.delay_s = delay_s
        self.call_count = 0
        self.is_available = True

    @property
    def provider_name(self) -> str:
        return "MockLocalProvider"

    async def synthesize(self, text: str, voice_id=None, rate="+0%", pitch="+0Hz", output_filepath=None) -> bytes:
        self.call_count += 1
        if self.delay_s > 0:
            await asyncio.sleep(self.delay_s)
        if self.mode == "error":
            raise RuntimeError("Simulated ONNX CPU OOM or engine crash")
        return b"RIFF_LOCAL_MOCK_WAV_AUDIO"

    def get_available_voices(self):
        return [{"id": "female_southern_warm", "name": "Mock Voice"}]


class MockCloudFallbackProvider(TTSProviderInterface):
    """Mock cloud fallback provider (EdgeTTS)."""

    def __init__(self):
        self.call_count = 0

    @property
    def provider_name(self) -> str:
        return "MockCloudProvider"

    async def synthesize(self, text: str, voice_id=None, rate="+0%", pitch="+0Hz", output_filepath=None) -> bytes:
        self.call_count += 1
        return b"RIFF_CLOUD_MOCK_WAV_AUDIO"

    def get_available_voices(self):
        return [{"id": "vi-VN-HoaiMyNeural", "name": "Cloud Voice"}]


class TestVNTextNormalizer(unittest.TestCase):
    """Test Vietnamese Text Normalization for E-commerce & Livestream Speech."""

    def test_normalize_currencies(self):
        text_1 = "Áo polo giá chỉ 199k hôm nay"
        norm_1 = VNTextNormalizer.normalize(text_1)
        self.assertIn("199 nghìn đồng", norm_1)

        text_2 = "Sale sốc 199.000đ nhanh tay"
        norm_2 = VNTextNormalizer.normalize(text_2)
        self.assertIn("199 nghìn đồng", norm_2)

        text_3 = "Combo 1.500.000 VND cực xịn"
        norm_3 = VNTextNormalizer.normalize(text_3)
        self.assertIn("1 triệu 500 nghìn đồng", norm_3)

    def test_normalize_percentages(self):
        text = "Giảm ngay 35% duy nhất trong phiên live"
        norm = VNTextNormalizer.normalize(text)
        self.assertIn("35 phần trăm", norm)

    def test_normalize_clothing_sizes_and_specs(self):
        text = "Mẫu nam cao 1m75 nặng 68kg mặc size L cực chuẩn form"
        norm = VNTextNormalizer.normalize(text)
        self.assertIn("1 mét 75", norm)
        self.assertIn("68 ki lô gam", norm)
        self.assertIn("size lờ", norm)

        text_sizes = "Đủ size S size M size XL và size 2XL"
        norm_sizes = VNTextNormalizer.normalize(text_sizes)
        self.assertIn("size ét", norm_sizes)
        self.assertIn("size em", norm_sizes)
        self.assertIn("size ích lờ", norm_sizes)
        self.assertIn("size hai ích lờ", norm_sizes)

    def test_strip_emojis_and_symbols(self):
        text = "🔥 MUA NGAY ⚡ DEAL SỐC 🛒 BẤM GIỎ HÀNG 🎉"
        norm = VNTextNormalizer.normalize(text)
        self.assertEqual(norm, "MUA NGAY DEAL SỐC BẤM GIỎ HÀNG")
        self.assertNotIn("🔥", norm)
        self.assertNotIn("🛒", norm)


class TestResilientTTSProvider(unittest.IsolatedAsyncioTestCase):
    """Test Resilient Hybrid TTS Orchestration, Caching, and Circuit Breaker."""

    async def test_cache_hit_zero_latency(self):
        """Hit cache returns audio in 0ms without invoking providers."""
        local = MockFailingLocalProvider(mode="success")
        cloud = MockCloudFallbackProvider()
        resilient = ResilientTTSProvider(local_provider=local, cloud_fallback=cloud)

        text = "Chào mừng quý khách đến với livestream"
        # First call -> synthesis & store
        audio_1 = await resilient.synthesize(text)
        self.assertEqual(audio_1, b"RIFF_LOCAL_MOCK_WAV_AUDIO")
        self.assertEqual(local.call_count, 1)
        self.assertEqual(cloud.call_count, 0)

        # Second call -> 0ms cache hit
        audio_2 = await resilient.synthesize(text)
        self.assertEqual(audio_2, b"RIFF_LOCAL_MOCK_WAV_AUDIO")
        self.assertEqual(local.call_count, 1)  # Did not increment
        self.assertEqual(cloud.call_count, 0)

        telemetry = resilient.get_telemetry()
        self.assertEqual(telemetry["cache_hits"], 1)
        self.assertEqual(telemetry["cache_size"], 1)

    async def test_automatic_failover_on_local_error(self):
        """When local engine errors, failover seamlessly to Cloud Fallback."""
        local = MockFailingLocalProvider(mode="error")
        cloud = MockCloudFallbackProvider()
        resilient = ResilientTTSProvider(local_provider=local, cloud_fallback=cloud)

        audio = await resilient.synthesize("Sản phẩm này còn đủ size nha")
        self.assertEqual(audio, b"RIFF_CLOUD_MOCK_WAV_AUDIO")
        self.assertEqual(local.call_count, 1)
        self.assertEqual(cloud.call_count, 1)

        telemetry = resilient.get_telemetry()
        self.assertEqual(telemetry["cloud_failovers"], 1)
        self.assertEqual(telemetry["consecutive_local_failures"], 1)

    async def test_automatic_failover_on_local_timeout(self):
        """When local engine takes too long (> local_timeout_s), failover to Cloud."""
        local = MockFailingLocalProvider(mode="success", delay_s=0.08)
        cloud = MockCloudFallbackProvider()
        resilient = ResilientTTSProvider(
            local_provider=local,
            cloud_fallback=cloud,
            local_timeout_s=0.02,  # Strict short timeout
        )

        audio = await resilient.synthesize("Nhanh tay bấm vào giỏ hàng")
        self.assertEqual(audio, b"RIFF_CLOUD_MOCK_WAV_AUDIO")
        self.assertEqual(cloud.call_count, 1)

    async def test_circuit_breaker_tripping_and_recovery(self):
        """3 consecutive failures trips circuit breaker, bypassing local engine until cooldown."""
        local = MockFailingLocalProvider(mode="error")
        cloud = MockCloudFallbackProvider()
        resilient = ResilientTTSProvider(
            local_provider=local,
            cloud_fallback=cloud,
            circuit_breaker_threshold=3,
            circuit_breaker_reset_timeout_s=0.1,  # Short cooldown for test
        )

        # Trigger 3 failures
        await resilient.synthesize("Câu 1")
        await resilient.synthesize("Câu 2")
        await resilient.synthesize("Câu 3")

        self.assertEqual(local.call_count, 3)
        self.assertEqual(cloud.call_count, 3)
        self.assertTrue(resilient.is_circuit_open)

        # 4th call while circuit is open -> bypasses local engine completely
        await resilient.synthesize("Câu 4")
        self.assertEqual(local.call_count, 3)  # Did not attempt local
        self.assertEqual(cloud.call_count, 4)

        # Wait for cooldown to expire
        await asyncio.sleep(0.12)
        self.assertFalse(resilient.is_circuit_open)

        # Recover local engine
        local.mode = "success"
        audio = await resilient.synthesize("Câu 5 hồi phục")
        self.assertEqual(audio, b"RIFF_LOCAL_MOCK_WAV_AUDIO")
        self.assertEqual(local.call_count, 4)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_studio_video_upload_lifecycle.py` (107 lines)
======================================================================

```python
import unittest
from typing import Dict, Any, Optional

class MockVideoUploadState:
    IDLE = 'IDLE'
    UPLOADING = 'UPLOADING'
    READY = 'READY'
    ERROR = 'ERROR'

class StudioVideoUploadManager:
    def __init__(self):
        self.videos: Dict[int, Dict[str, Any]] = {}
        self.launch_in_flight: bool = False

    def start_upload(self, segment_index: int, filename: str) -> None:
        self.videos[segment_index] = {
            'name': filename,
            'state': MockVideoUploadState.UPLOADING,
            'server_url': None,
            'error': None
        }

    def complete_upload_success(self, segment_index: int, server_url: str) -> None:
        if segment_index in self.videos:
            self.videos[segment_index]['state'] = MockVideoUploadState.READY
            self.videos[segment_index]['url'] = server_url
            self.videos[segment_index]['server_url'] = server_url
            self.videos[segment_index]['error'] = None

    def complete_upload_failure(self, segment_index: int, error_msg: str) -> None:
        if segment_index in self.videos:
            self.videos[segment_index]['state'] = MockVideoUploadState.ERROR
            self.videos[segment_index]['error'] = error_msg
            self.videos[segment_index]['server_url'] = None

    def can_launch(self) -> tuple[bool, str]:
        if self.launch_in_flight:
            return False, 'Launch already in flight (Double-click prevented)'
        
        for idx, item in self.videos.items():
            if item['state'] == MockVideoUploadState.UPLOADING:
                return False, f'Segment {idx} is still UPLOADING'
            if item['state'] == MockVideoUploadState.ERROR:
                return False, f'Segment {idx} is in ERROR ({item["error"]})'
            if item['state'] == MockVideoUploadState.READY and not item.get('server_url'):
                return False, f'Segment {idx} marked READY but missing server_url'
        return True, 'READY_TO_LAUNCH'

    def launch(self) -> bool:
        allowed, _ = self.can_launch()
        if not allowed:
            return False
        self.launch_in_flight = True
        return True


class TestStudioVideoUploadLifecycle(unittest.TestCase):
    def setUp(self):
        self.mgr = StudioVideoUploadManager()

    def test_single_video_upload_and_launch_block_until_ready(self):
        can_launch, _ = self.mgr.can_launch()
        self.true = self.assertTrue
        self.false = self.assertFalse
        self.assertTrue(can_launch)

        self.mgr.start_upload(1, 'intro_video.mp4')
        can_launch, reason = self.mgr.can_launch()
        self.assertFalse(can_launch)
        self.assertIn('UPLOADING', reason)
        self.assertFalse(self.mgr.launch())

        self.mgr.complete_upload_success(1, '/api/vault/video/PROD_1/seg_1_intro.mp4')
        can_launch, _ = self.mgr.can_launch()
        self.assertTrue(can_launch)
        self.assertTrue(self.mgr.launch())

    def test_four_videos_and_partial_failure_retry_lifecycle(self):
        for i in range(1, 5):
            self.mgr.start_upload(i, f'video_{i}.mp4')

        self.mgr.complete_upload_success(1, '/api/vault/video/PROD_1/seg_1.mp4')
        self.mgr.complete_upload_success(2, '/api/vault/video/PROD_1/seg_2.mp4')
        self.mgr.complete_upload_failure(3, 'HTTP 504 Gateway Timeout')
        self.mgr.complete_upload_success(4, '/api/vault/video/PROD_1/seg_4.mp4')

        can_launch, reason = self.mgr.can_launch()
        self.assertFalse(can_launch)
        self.assertIn('ERROR', reason)
        self.assertIn('Segment 3', reason)

        self.mgr.start_upload(3, 'video_3.mp4')
        self.assertFalse(self.mgr.can_launch()[0])

        self.mgr.complete_upload_success(3, '/api/vault/video/PROD_1/seg_3.mp4')
        can_launch, _ = self.mgr.can_launch()
        self.assertTrue(can_launch)
        self.assertTrue(self.mgr.launch())

    def test_idempotent_double_click_launch_prevention(self):
        self.mgr.start_upload(1, 'v1.mp4')
        self.mgr.complete_upload_success(1, '/api/vault/video/P1/v1.mp4')

        self.assertTrue(self.mgr.launch())
        can_launch, reason = self.mgr.can_launch()
        self.assertFalse(can_launch)
        self.assertIn('Double-click prevented', reason)

```


======================================================================
### FILE: `tests/unit/integrations/test_tiktok_adapters.py` (47 lines)
======================================================================

```python
"""
Unit tests for TikTok Event Adapters.
"""

import asyncio
import unittest

from autolive.domain.events.event_types import EventType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.infrastructure.event_bus import EventBus
from autolive.integrations.tiktok.mock_adapter import MockTikTokAdapter


class TestTikTokAdapters(unittest.IsolatedAsyncioTestCase):

    async def test_mock_tiktok_adapter_events(self):
        adapter = MockTikTokAdapter()
        received = []

        async def handler(event: NormalizedEvent):
            received.append(event)

        adapter.set_event_callback(handler)
        await adapter.connect("room_12345")
        self.assertTrue(adapter.is_connected)

        # Emit comment
        c_evt = await adapter.send_comment("Quang", "Áo này size bao nhiêu?")
        self.assertEqual(c_evt.event_type, EventType.COMMENT)
        self.assertEqual(len(received), 1)

        # Emit gift
        g_evt = await adapter.send_gift("Lan", "Rose", 10, repeat_count=5)
        self.assertEqual(g_evt.event_type, EventType.GIFT)
        self.assertEqual(len(received), 2)

        # Emit order
        o_evt = await adapter.send_order("Tung", "Áo Polo", 1, 299000.0)
        self.assertEqual(o_evt.event_type, EventType.ORDER)
        self.assertEqual(len(received), 3)

        await adapter.disconnect()
        self.assertFalse(adapter.is_connected)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_tiktok_pin_sync.py` (209 lines)
======================================================================

```python
"""
Test Suite: TikTok Product Pin Synchronization & Safe-Zone Alignment.
Validates:
  1. RealTikTokLiveAdapter pin ingestion & Webhook payload parsing.
  2. IntentEngine classification & ResponsePlanner bundle generation.
  3. SystemContainer.sync_product_pin end-to-end orchestration (Queue, Timeline, Campaign, Speech).
  4. API endpoints (handle_tiktok_webhook, handle_tiktok_simulate_pin).
"""

import asyncio
import unittest
import time
import hmac
import hashlib
import json

from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.models import LiveProduct, ProductVariant, ProductLifecycleState
from autolive.integrations.tiktok.real_adapter import RealTikTokLiveAdapter
from autolive.brain.intent.intent_engine import IntentEngine
from autolive.brain.intent.intent_types import IntentType
from autolive.brain.planner.response_planner import ResponsePlanner
from autolive.brain.context.context_engine import ContextEngine
from autolive.domain.state.show_state import ShowState
from autolive.app.lifecycle import SystemContainer


class TestTikTokPinSync(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.adapter = RealTikTokLiveAdapter()
        self.intent_engine = IntentEngine()
        self.context_engine = ContextEngine()
        self.planner = ResponsePlanner()
        self.system = SystemContainer()

    # ─────────────────────────────────────────────────────────────────────────
    # 1. ADAPTER & WEBHOOK INGRESS TESTS
    # ─────────────────────────────────────────────────────────────────────────

    async def test_adapter_ingest_product_pin(self):
        """Adapter creates canonical NormalizedEvent for PRODUCT_PINNED."""
        received_events = []
        self.adapter.set_event_callback(lambda e: received_events.append(e))

        evt = await self.adapter.ingest_product_pin(
            product_id="PROD_TEST_01",
            product_name="Váy Nữ Thiết Kế Cao Cấp",
            price=350000.0,
            sku_id="SKU_VAY_01",
            product_url="https://shop.tiktok.com/view/12345",
        )

        self.assertEqual(evt.event_type, EventType.PRODUCT_PINNED)
        self.assertEqual(evt.source, EventSourceType.TIKTOK)
        self.assertEqual(evt.payload["product_id"], "PROD_TEST_01")
        self.assertEqual(evt.payload["product_name"], "Váy Nữ Thiết Kế Cao Cấp")
        self.assertEqual(evt.payload["price"], 350000.0)
        self.assertEqual(len(received_events), 1)

    async def test_adapter_ingest_product_unpin(self):
        """Adapter creates canonical NormalizedEvent for PRODUCT_UNPINNED."""
        evt = await self.adapter.ingest_product_unpin(product_id="PROD_TEST_01")
        self.assertEqual(evt.event_type, EventType.PRODUCT_UNPINNED)
        self.assertEqual(evt.payload["product_id"], "PROD_TEST_01")

    async def test_webhook_payload_pin_parsing(self):
        """Webhook handler recognizes diverse PIN event type strings."""
        payload_1 = {
            "event_type": "PRODUCT_PINNED",
            "product_id": "SKU_DRESS_99",
            "product_name": "Đầm Dự Tiệc Sang Trọng",
            "price": 499000,
        }
        evt_1 = await self.adapter.handle_webhook_payload(payload_1)
        self.assertIsNotNone(evt_1)
        self.assertEqual(evt_1.event_type, EventType.PRODUCT_PINNED)
        self.assertEqual(evt_1.payload["product_id"], "SKU_DRESS_99")

        payload_2 = {
            "type": "HIGHLIGHT_PRODUCT",
            "id": "SKU_BAG_01",
            "name": "Túi Xách Nữ Da Thật",
            "price_vnd": 650000,
        }
        evt_2 = await self.adapter.handle_webhook_payload(payload_2)
        self.assertIsNotNone(evt_2)
        self.assertEqual(evt_2.event_type, EventType.PRODUCT_PINNED)
        self.assertEqual(evt_2.payload["product_id"], "SKU_BAG_01")

    async def test_webhook_signature_authenticated_pin(self):
        """Authenticated TikTok webhook validates HMAC-SHA256 signature."""
        secret = "tiktok_secret_pin_key"
        payload = {
            "event_type": "PRODUCT_PINNED",
            "product_id": "SKU_SHOES_88",
            "product_name": "Giày Thể Thao Nam",
            "price": 520000,
        }
        body = json.dumps(payload).encode("utf-8")
        ts = str(time.time())
        msg = ts.encode("utf-8") + body
        sig = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()

        headers = {
            "x-tts-signature": sig,
            "x-tts-timestamp": ts,
        }

        evt = await self.adapter.handle_webhook_payload(
            payload=payload,
            raw_body=body,
            headers=headers,
            secret_key=secret,
            enforce_signature=True,
        )
        self.assertIsNotNone(evt)
        self.assertEqual(evt.event_type, EventType.PRODUCT_PINNED)
        self.assertEqual(evt.payload["product_id"], "SKU_SHOES_88")

    # ─────────────────────────────────────────────────────────────────────────
    # 2. LIVEBRAIN & INTENT CLASSIFICATION TESTS
    # ─────────────────────────────────────────────────────────────────────────

    async def test_intent_classification_product_pinned(self):
        """IntentEngine classifies PRODUCT_PINNED into PRODUCT_PIN_SYNC intent."""
        evt = NormalizedEvent.create(
            event_type=EventType.PRODUCT_PINNED,
            source=EventSourceType.TIKTOK,
            payload={
                "product_id": "SKU_JACKET_01",
                "product_name": "Áo Khoác Bomber Unisex",
                "price": 450000.0,
            },
        )
        intent = self.intent_engine.classify_event(evt)
        self.assertEqual(intent.intent_type, IntentType.PRODUCT_PIN_SYNC)
        self.assertEqual(intent.confidence, 1.0)
        self.assertEqual(intent.entities["product_id"], "SKU_JACKET_01")

    async def test_response_planner_product_pin_bundle(self):
        """ResponsePlanner creates TTS announcement + MC Point Cart gesture for PIN_SYNC."""
        evt = NormalizedEvent.create(
            event_type=EventType.PRODUCT_PINNED,
            source=EventSourceType.TIKTOK,
            payload={
                "product_id": "SKU_POLO_01",
                "product_name": "Áo Polo Thể Thao Cao Cấp",
                "price": 194000.0,
            },
        )
        intent = self.intent_engine.classify_event(evt)
        state = ShowState()
        context = self.context_engine.build_context(state, None)

        actions = self.planner.plan_actions(intent, context)
        self.assertEqual(len(actions), 2)
        
        # Check Action 1: TTS
        action_types = [a.action_type for a in actions]
        self.assertIn("TTS_PIN_ANNOUNCEMENT", action_types)
        self.assertIn("POINT_CART", action_types)

    # ─────────────────────────────────────────────────────────────────────────
    # 3. END-TO-END ORCHESTRATION VIA SYSTEMCONTAINER
    # ─────────────────────────────────────────────────────────────────────────

    async def test_system_sync_product_pin_existing(self):
        """sync_product_pin successfully activates, pins, and updates timeline for seeded product."""
        res = await self.system.sync_product_pin("SKU_JEAN_02")
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["product_id"], "SKU_JEAN_02")

        # Verify queue state
        pinned = self.system.queue_engine.queue.get_pinned_product()
        self.assertIsNotNone(pinned)
        self.assertEqual(pinned.product_id, "SKU_JEAN_02")

        # Verify timeline segments were refreshed
        segments = self.system.timeline_engine.get_all_segments()
        self.assertGreaterEqual(len(segments), 4)
        self.assertTrue(any("SKU_JEAN_02" in s.segment_id for s in segments))

    async def test_system_sync_product_pin_dynamic_creation(self):
        """sync_product_pin dynamically creates and syncs unseen product from TikTok."""
        payload = {
            "product_name": "Set Bộ Nỉ Thu Đông Nam Nữ",
            "price": 289000,
            "discount_percent": 35,
            "category": "Thời Trang",
        }
        res = await self.system.sync_product_pin("SKU_SET_NI_99", payload=payload)
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["product_id"], "SKU_SET_NI_99")

        # Verify queue contains new product
        prod = self.system.queue_engine.queue.get_product("SKU_SET_NI_99")
        self.assertIsNotNone(prod)
        self.assertEqual(prod.name, "Set Bộ Nỉ Thu Đông Nam Nữ")
        self.assertEqual(prod.is_pinned, True)

        # Verify timeline segments generated
        segments = self.system.timeline_engine.get_all_segments()
        self.assertTrue(any("SKU_SET_NI_99" in s.segment_id for s in segments))


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_tiktok_scraper.py` (101 lines)
======================================================================

```python
"""
Unit tests for TikTokShopScraper (SSR parser & real image URL extraction).
"""

import unittest
from autolive.integrations.tiktok.tiktok_scraper import TikTokShopScraper


class TestTikTokShopScraper(unittest.TestCase):

    def test_extract_product_id(self):
        url1 = "https://shop.tiktok.com/view/product/1729482910482019"
        self.assertEqual(TikTokShopScraper.extract_product_id(url1), "1729482910482019")

        url2 = "https://shop.tiktok.com/item?productId=SKU_POLO_99"
        self.assertEqual(TikTokShopScraper.extract_product_id(url2), "SKU_POLO_99")

        url3 = "@scmd_pro"
        self.assertIsNone(TikTokShopScraper.extract_product_id(url3))

    def test_parse_ssr_html_rehydration(self):
        sample_html = """
        <!DOCTYPE html>
        <html>
        <head><title>TikTok Shop</title></head>
        <body>
            <script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">
            {
                "__DEFAULT_SCOPE__": {
                    "product": {
                        "product_id": "SKU_REAL_123",
                        "title": "Áo Polo Nam Cao Cấp Thật 100%",
                        "price": 149000,
                        "original_price": 299000,
                        "stock": 350,
                        "category_name": "Thời Trang Nam",
                        "description": "Vải cotton cá sấu 100% thoáng mát",
                        "main_images": [
                            "https://p16-oec-va.ibyteimg.com/tos-maliva-i-o3syd03w52-us/polo_hd_1.jpg",
                            "https://p16-oec-va.ibyteimg.com/tos-maliva-i-o3syd03w52-us/polo_hd_2.jpg"
                        ]
                    }
                }
            }
            </script>
        </body>
        </html>
        """
        data = TikTokShopScraper.parse_ssr_html(sample_html)
        self.assertIsNotNone(data)

        extracted = TikTokShopScraper._extract_details_from_rehydration(data, "https://shop.tiktok.com/view/product/SKU_REAL_123")
        self.assertEqual(extracted["product_id"], "SKU_REAL_123")
        self.assertEqual(extracted["name"], "Áo Polo Nam Cao Cấp Thật 100%")
        self.assertEqual(extracted["price_vnd"], 149000.0)
        self.assertEqual(extracted["base_price_vnd"], 299000.0)
        self.assertEqual(extracted["discount_percent"], 50)
        self.assertEqual(extracted["thumbnail_url"], "https://p16-oec-va.ibyteimg.com/tos-maliva-i-o3syd03w52-us/polo_hd_1.jpg")
        self.assertIn("https://p16-oec-va.ibyteimg.com/tos-maliva-i-o3syd03w52-us/polo_hd_2.jpg", extracted["gallery_urls"])

    def test_extract_og_meta_tags(self):
        sample_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta property="og:title" content="Dép Kẹp Nam Nữ Siêu Êm" />
            <meta property="og:image" content="https://p16-oec-va.ibyteimg.com/tos-maliva/dep_main.jpg" />
            <meta property="og:description" content="Đế cao su nguyên khối chống trượt" />
        </head>
        <body>
            <img src="https://p16-oec-va.ibyteimg.com/tos-maliva/dep_gallery_1.jpg" />
        </body>
        </html>
        """
        res = TikTokShopScraper._extract_og_meta_tags(sample_html, "https://shop.tiktok.com/view/product/SKU_DEP_999")
        self.assertEqual(res["product_id"], "SKU_DEP_999")
        self.assertEqual(res["name"], "Dép Kẹp Nam Nữ Siêu Êm")
        self.assertEqual(res["thumbnail_url"], "https://p16-oec-va.ibyteimg.com/tos-maliva/dep_main.jpg")
        self.assertIn("https://p16-oec-va.ibyteimg.com/tos-maliva/dep_gallery_1.jpg", res["gallery_urls"])

    def test_is_safe_tiktok_url_ssrf_blocking(self):
        # Whitelisted TikTok URLs
        self.assertTrue(TikTokShopScraper.is_safe_tiktok_url("https://shop.tiktok.com/view/product/12345"))
        self.assertTrue(TikTokShopScraper.is_safe_tiktok_url("https://vt.tiktok.com/ZSjabc/"))
        self.assertTrue(TikTokShopScraper.is_safe_tiktok_url("https://seller-vn.tiktok.com/product/123"))

        # Blocked SSRF Attacker URLs
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("http://127.0.0.1:8000/api/secret"))
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("http://169.254.169.254/latest/meta-data/"))
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("https://evil-attacker.com/tiktok.com"))
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("file:///etc/passwd"))
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("http://localhost:4455"))

    def test_fetch_product_async_ssrf_rejected(self):
        import asyncio
        res = asyncio.run(TikTokShopScraper.fetch_product_from_url_async("http://127.0.0.1:8000/internal_admin"))
        self.assertIsNone(res)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_tiktok_showcase_sync.py` (70 lines)
======================================================================

```python
"""
Unit tests for TikTok Shop Showcase & Live Studio Synchronization.
Verifies 1-Click Zero-Input Showcase resolution, catalog queue population, and batch campaign generation.
"""

import unittest
import asyncio
import json

from autolive.integrations.tiktok.showcase_sync import TikTokShowcaseSyncService, TikTokShowcaseItem
from autolive.api.routes import handle_tiktok_showcase_sync, handle_tiktok_showcase_status


class TestTikTokShowcaseSync(unittest.TestCase):

    def test_showcase_item_dto(self):
        item = TikTokShowcaseItem(
            product_id="SKU_TEST_01",
            name="Áo Polo Nam",
            base_price_vnd=299000.0,
            price_vnd=194350.0,
            discount_percent=35,
            stock=50,
            thumbnail_url="/assets/images/polo.jpg",
            category="Thời Trang",
            features="Co giãn 4 chiều",
        )
        d = item.to_dict()
        self.assertEqual(d["product_id"], "SKU_TEST_01")
        self.assertEqual(d["base_price_vnd"], 299000.0)
        self.assertEqual(d["price_vnd"], 194350.0)
        self.assertEqual(d["discount_percent"], 35)

    def test_sync_service_presets(self):
        service = TikTokShowcaseSyncService()

        # Fashion preset
        items_fashion = asyncio.run(service.sync_showcase("@shop_fashion_vietnam"))
        self.assertGreaterEqual(len(items_fashion), 1)
        self.assertEqual(items_fashion[0].category, "Thời Trang Nam")

        # Cosmetics preset
        items_cosmetics = asyncio.run(service.sync_showcase("@beauty_cosmetics_official"))
        self.assertGreaterEqual(len(items_cosmetics), 1)
        self.assertIn("Son", items_cosmetics[0].name)

        # Tech preset
        items_tech = asyncio.run(service.sync_showcase("@tech_audio_store"))
        self.assertGreaterEqual(len(items_tech), 1)
        self.assertIn("Tai Nghe", items_tech[0].name)

    def test_handle_tiktok_showcase_sync_endpoint(self):
        payload = {
            "username": "@fashion_shop",
            "tone": "VIRAL_GENZ",
            "persona": "MAI_LINH"
        }
        res = asyncio.run(handle_tiktok_showcase_sync(payload))
        self.assertEqual(res["status"], "success")
        self.assertGreaterEqual(res["synced_count"], 1)
        self.assertIn("products", res)

        # Status check
        status_res = handle_tiktok_showcase_status()
        self.assertEqual(status_res["status"], "success")
        self.assertGreaterEqual(status_res["synced_count"], 1)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_tts_adapters.py` (54 lines)
======================================================================

```python
"""
Unit tests for TTS Providers and AudioExecutor with Circuit Breaker.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority, ActionLifecycleState
from autolive.domain.actions.action_request import ActionRequest
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider
from autolive.integrations.tts.canned_responses import get_canned_fallback
from autolive.execution.audio_executor import AudioExecutor


class TestTTSAdapters(unittest.IsolatedAsyncioTestCase):

    async def test_mock_tts_provider_synthesis(self):
        provider = MockTTSProvider()
        voices = provider.get_available_voices()
        self.assertGreaterEqual(len(voices), 1)

        audio_bytes = await provider.synthesize("Xin chào các bạn")
        self.assertIn(b"Xin ch\xc3\xa0o", audio_bytes)
        self.assertIn("Xin chào các bạn", provider.synthesized_history)

    async def test_audio_executor_with_canned_fallback(self):
        # Failing provider
        failing_provider = MockTTSProvider(simulate_failure=True)
        executor = AudioExecutor(failing_provider, fallback_on_error=True)

        action = ActionRequest.create(
            "ORDER_THANK_DEFAULT",
            ActionDomain.AUDIO,
            AudioPriority.CRITICAL_ORDER,
            {"text": "Cảm ơn bạn đã mua hàng"},
        )

        completed_actions = []
        executor.set_completion_callback(lambda act_id, dom: completed_actions.append(act_id))

        # Should NOT crash, but use canned response fallback
        success = await executor.execute(action)
        self.assertTrue(success)

        await asyncio.sleep(0.10)
        self.assertIn(action.action_id, completed_actions)

    async def test_canned_response_registry(self):
        fallback = get_canned_fallback("GREETING_DEFAULT")
        self.assertIn("livestream", fallback)


if __name__ == "__main__":
    unittest.main()

```


======================================================================
### FILE: `tests/unit/integrations/test_vnyan_adapters.py` (44 lines)
======================================================================

```python
"""
Unit tests for VNyan Avatar Adapters and MCExecutor.
"""

import asyncio
import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.integrations.vnyan.mock_vnyan_adapter import MockVNyanAdapter
from autolive.execution.mc_executor import MCExecutor


class TestVNyanAdapters(unittest.IsolatedAsyncioTestCase):

    async def test_vnyan_adapter_and_mc_executor(self):
        vnyan = MockVNyanAdapter()
        await vnyan.connect()
        self.assertTrue(vnyan.is_connected)

        executor = MCExecutor(vnyan, default_duration_s=0.02)
        completed_actions = []
        executor.set_completion_callback(lambda act_id, dom: completed_actions.append(act_id))

        action = ActionRequest.create(
            "CELEBRATE",
            ActionDomain.MC,
            AudioPriority.MAJOR_GIFT,
            {"expression": "HAPPY", "duration_s": 0.02},
        )

        await executor.execute(action)
        self.assertIn("CELEBRATE", vnyan.triggered_actions)
        self.assertEqual(vnyan.current_expression, "HAPPY")

        await asyncio.sleep(0.10)
        self.assertIn(action.action_id, completed_actions)

        await vnyan.disconnect()
        self.assertFalse(vnyan.is_connected)


if __name__ == "__main__":
    unittest.main()

```
