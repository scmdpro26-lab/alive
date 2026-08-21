"""
ProductSequencer: Automatic Multi-Product Rotation Engine (Cải Tiến 5).

Triết lý: "Treo Máy Ra Đơn" — tự động luân phiên qua toàn bộ sản phẩm trong hàng đợi
mà không cần người dùng can thiệp bất kỳ điều gì.

Design decisions:
  - Runs as a background asyncio coroutine alongside TimelineEngine.
  - Uses ProductQueueEngine.rotate_to_next_product() — existing FSM-validated method.
  - Generates fresh campaign scripts via CampaignGenerator on each product switch.
  - Graceful noop when queue has only 1 product (no crash, no loud error).
  - Entirely optional: disabled by default, enabled via API or config.
  - Does NOT touch LiveDirector directly; only updates timeline segments and queue state.
"""

import asyncio
import logging
from dataclasses import dataclass
from typing import Optional, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from autolive.engines.queue_engine import ProductQueueEngine
    from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment
    from autolive.engines.campaign_generator import CampaignGenerator, CampaignTone, HostPersona

logger = logging.getLogger(__name__)

# OBS scene name mapping for sequencer-generated segments
_SEGMENT_TYPE_TO_OBS_SCENE: dict = {
    "HOOK":         "SCENE_MAIN",
    "BODY_CLOSEUP": "SCENE_BROLL",
    "BODY_MODEL":   "SCENE_BROLL",
    "CTA":          "SCENE_MAIN",
}


import math

MIN_SEQUENCER_INTERVAL_S: float = 15.0


@dataclass
class SequencerConfig:
    """Configuration for the Multi-Product Sequencer."""
    enabled: bool = False
    interval_s: float = 480.0   # 8 minutes per product (adjustable via API)
    announce_transition: bool = True  # Whether to speak "Tiếp theo..." before switching

    def __post_init__(self):
        try:
            val = float(self.interval_s)
        except (TypeError, ValueError):
            raise ValueError(f"interval_s must be a valid number, got {self.interval_s}")
        if math.isnan(val) or math.isinf(val) or val < MIN_SEQUENCER_INTERVAL_S:
            raise ValueError(f"interval_s must be >= {MIN_SEQUENCER_INTERVAL_S}s, got {val}")
        self.interval_s = val


class ProductSequencer:
    """
    Automatically rotates through the product queue on a fixed interval.

    Lifecycle:
      start()  → launches background loop (idempotent)
      stop()   → cancels loop gracefully
      rotate() → force an immediate rotation (usable via API)
    """

    def __init__(
        self,
        queue_engine: "ProductQueueEngine",
        timeline_engine: "TimelineEngine",
        campaign_generator: "CampaignGenerator",
        config: Optional[SequencerConfig] = None,
        policy_guard: Optional[Any] = None,
        gateway: Optional[Any] = None,
    ):
        self._queue_engine = queue_engine
        self._timeline_engine = timeline_engine
        self._campaign_generator = campaign_generator
        self._config = config or SequencerConfig()
        self._policy_guard = policy_guard
        self._gateway = gateway
        self._is_running: bool = False
        self._loop_task: Optional[asyncio.Task] = None

    # ─── Public API ──────────────────────────────────────────────────────────

    @property
    def config(self) -> SequencerConfig:
        return self._config

    @property
    def is_running(self) -> bool:
        return self._is_running

    def configure(self, config: SequencerConfig) -> None:
        """Reconfigure the sequencer. Restarts loop if already running."""
        self._config = config
        logger.info(
            f"[ProductSequencer] Reconfigured: enabled={config.enabled}, "
            f"interval={config.interval_s}s"
        )
        if not config.enabled:
            self.stop()
        elif self._is_running:
            if self._loop_task and not self._loop_task.done():
                self._loop_task.cancel()
            try:
                loop = asyncio.get_running_loop()
                self._loop_task = loop.create_task(self._run_sequencer_loop())
            except RuntimeError:
                self._loop_task = asyncio.create_task(self._run_sequencer_loop())

    def start(self) -> None:
        """Start the sequencer loop (only if enabled in config and ≥2 products in queue)."""
        if not self._config.enabled:
            logger.info("[ProductSequencer] Disabled — not starting.")
            return
        if self._is_running and self._loop_task and not self._loop_task.done():
            return
        queue_size = len(self._queue_engine.queue.products) if hasattr(self._queue_engine, "queue") and self._queue_engine.queue else 0
        if queue_size < 2:
            logger.info(
                f"[ProductSequencer] Only {queue_size} product(s) in queue — "
                "sequencer requires ≥2 to rotate. Not starting."
            )
            return
        self._is_running = True
        try:
            loop = asyncio.get_running_loop()
            self._loop_task = loop.create_task(self._run_sequencer_loop())
        except RuntimeError:
            self._loop_task = asyncio.create_task(self._run_sequencer_loop())
        logger.info(
            f"[ProductSequencer] Started — rotating every {self._config.interval_s}s "
            f"across {queue_size} products."
        )

    def stop(self) -> None:
        """Stop the sequencer loop gracefully."""
        self._is_running = False
        if self._loop_task and not self._loop_task.done():
            self._loop_task.cancel()
        self._loop_task = None
        logger.info("[ProductSequencer] Stopped.")

    async def rotate(self) -> Optional[str]:
        """
        Force an immediate product rotation.
        Returns the new product name, or None if no rotation occurred.
        """
        return await self._rotate_and_reload(force=True)

    # ─── Core logic ───────────────────────────────────────────────────────────

    async def _run_sequencer_loop(self) -> None:
        """Background loop — waits interval_s then rotates."""
        while self._is_running:
            try:
                sleep_duration = max(MIN_SEQUENCER_INTERVAL_S, float(getattr(self._config, "interval_s", MIN_SEQUENCER_INTERVAL_S)))
                await asyncio.sleep(sleep_duration)
            except asyncio.CancelledError:
                break

            if not self._is_running:
                break

            await self._rotate_and_reload()

    async def _rotate_and_reload(self, force: bool = False) -> Optional[str]:
        """
        Core rotation step:
        1. Check if a next queued product exists (noop if not).
        2. Call ProductQueueEngine.rotate_to_next_product() (FSM-validated).
        3. Generate fresh campaign scripts via CampaignGenerator.
        4. Push new TimelineSegments into the live timeline.
        """
        from autolive.engines.campaign_generator import CampaignTone, HostPersona
        from autolive.engines.timeline_engine import TimelineSegment

        from autolive.domain.actions.action_types import ActionDomain, AudioPriority
        from autolive.domain.actions.action_request import ActionRequest

        curr_prod = self._queue_engine.queue.get_active_product()
        next_prod = self._queue_engine.queue.next_queued_product()
        if not next_prod:
            logger.info(
                "[ProductSequencer] No next queued product found. "
                "Staying on current product."
            )
            return None

        # Policy Guard validation (B0-03)
        if self._policy_guard:
            eval_res = self._policy_guard.evaluate_rotation_proposal(curr_prod, next_prod)
            if not self._policy_guard.is_executable(eval_res, operator_approved=False):
                logger.info(
                    f"[ProductSequencer] Policy Guard rejected rotation: {eval_res.reason} (decision={eval_res.decision.value})"
                )
                return None

        logger.info(
            f"[ProductSequencer] Rotating from current → '{next_prod.name}' "
            f"({'forced' if force else 'scheduled'})"
        )

        # Step 2: Rotate exclusively via Gateway under Control Plane supervision (B0-03, B0-05)
        if not self._gateway:
            raise RuntimeError("ExecutionGateway is mandatory for ProductSequencer.")

        action_rot = ActionRequest.create(
            action_type="ROTATE_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={},
        )
        await self._gateway.submit_and_execute(action_rot)
        rotated = self._queue_engine.queue.get_active_product()

        if not rotated:
            logger.warning("[ProductSequencer] ROTATE_PRODUCT execution did not activate product — skipping.")
            return None

        # Step 3: Auto-pin the new product via Gateway under Policy Guard supervision
        try:
            if self._policy_guard:
                eval_pin = self._policy_guard.evaluate_pin_proposal(rotated)
                if not self._policy_guard.is_executable(eval_pin, operator_approved=False):
                    logger.info(f"[ProductSequencer] Auto-pin skipped by policy: {eval_pin.reason}")
                else:
                    action_pin = ActionRequest.create(
                        action_type="PIN_PRODUCT",
                        domain=ActionDomain.COMMERCE,
                        priority=AudioPriority.CRITICAL_ORDER,
                        payload={"product_id": rotated.product_id},
                    )
                    await self._gateway.submit_and_execute(action_pin)
            else:
                action_pin = ActionRequest.create(
                    action_type="PIN_PRODUCT",
                    domain=ActionDomain.COMMERCE,
                    priority=AudioPriority.CRITICAL_ORDER,
                    payload={"product_id": rotated.product_id},
                )
                await self._gateway.submit_and_execute(action_pin)
        except Exception as e:
            logger.warning(f"[ProductSequencer] Auto-pin failed for '{rotated.product_id}': {e}")

        # Step 4: Determine best tone & persona for this product category
        tone, persona = self._infer_tone_and_persona(rotated)

        # Step 5: Generate campaign scripts with truthful current stock count (P3-05)
        try:
            plan = self._campaign_generator.generate_campaign(
                product_name=rotated.name,
                price=float(rotated.base_price_vnd),
                discount_percent=int(rotated.active_discount_percent or 30),
                tone=tone,
                persona=persona,
                key_features=rotated.script.feature_script if rotated.script else "",
                current_stock=rotated.available_stock or rotated.total_stock or None,
            )
        except Exception as e:
            logger.error(f"[ProductSequencer] Campaign generation failed: {e}")
            return None

        # Step 6: Map to TimelineSegments with smart context video from Product Vault + variants + OBS scene names
        try:
            from autolive.integrations.tiktok.product_vault import ProductVaultManager
            vault_mgr = ProductVaultManager()
            smart_videos = vault_mgr.resolve_smart_segment_videos(rotated.product_id)
        except Exception:
            smart_videos = {}

        new_segments = []
        for s in plan.segments:
            seg_script = s.script_vietnamese
            if rotated.script:
                custom_text = rotated.script.get_segment_script(s.segment_index)
                if custom_text and len(custom_text.strip()) > 0:
                    seg_script = custom_text

            seg_video_url = s.video_url
            if s.segment_index in smart_videos and smart_videos[s.segment_index].get("video_url"):
                seg_video_url = smart_videos[s.segment_index]["video_url"]

            if rotated.content:
                custom_vid = rotated.content.get_segment_video_url(s.segment_index)
                if custom_vid:
                    seg_video_url = custom_vid

            new_segments.append(
                TimelineSegment(
                    segment_id=f"seq_{rotated.product_id}_seg_{s.segment_index}",
                    title=s.title,
                    script_text=seg_script,
                    script_variants=tuple(s.script_variants) if s.script_variants else (),
                    duration_s=s.recommended_duration_s,
                    video_url=seg_video_url,
                    broll_layout=s.broll_layout,
                    obs_scene_name=_SEGMENT_TYPE_TO_OBS_SCENE.get(s.segment_type, "SCENE_MAIN"),
                )
            )

        # Step 7: Hot-swap the live timeline (takes effect on next segment iteration)
        self._timeline_engine.set_segments(new_segments)

        logger.info(
            f"[ProductSequencer] ✅ Rotated to '{rotated.name}' — "
            f"{len(new_segments)} segments loaded into timeline."
        )
        return rotated.name

    @staticmethod
    def _infer_tone_and_persona(product) -> tuple:
        """
        Infer best CampaignTone and HostPersona from product category.
        Falls back to VIRAL_GENZ / MAI_LINH if category is unrecognized.
        """
        from autolive.engines.campaign_generator import CampaignTone, HostPersona

        category = (getattr(product, "category", "") or "").lower()

        if any(k in category for k in ["mỹ phẩm", "cosmetic", "chăm sóc", "serum", "kem"]):
            return CampaignTone.FRIENDLY_REVIEW, HostPersona.HA_MY
        elif any(k in category for k in ["gia dụng", "kitchen", "home", "bếp", "nồi", "máy"]):
            return CampaignTone.FAST_CLEARANCE, HostPersona.MINH_QUAN
        elif any(k in category for k in ["phụ kiện", "accessory", "túi", "ví", "kính"]):
            return CampaignTone.ELEGANT_LUXURY, HostPersona.HA_MY
        else:
            # Thời trang and everything else
            return CampaignTone.VIRAL_GENZ, HostPersona.MAI_LINH
