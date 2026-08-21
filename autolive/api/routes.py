"""
REST API Routes for Show Control, Product Management, and Manual Overrides.
"""

from typing import Dict, Any, List, Optional
import logging

from autolive.domain.actions.action_types import ActionDomain, AudioPriority, ActionVerdict
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.policy.policy_guard import PolicyDecision
from autolive.app.lifecycle import system
from autolive.api.schemas import (
    ManualOverrideRequest,
    EventInjectionRequest,
)

logger = logging.getLogger(__name__)


_last_telemetry_ack: float = 0.0


def record_telemetry_ack() -> None:
    global _last_telemetry_ack
    import time
    _last_telemetry_ack = time.time()


def is_visual_output_verified(timeout_s: float = 2.5) -> bool:
    import time
    if _last_telemetry_ack == 0.0:
        return False
    return (time.time() - _last_telemetry_ack) <= timeout_s


def get_show_state_dto() -> Dict[str, Any]:
    """Return rich serialized ShowState DTO with LiveProductQueue & Funnel Metrics."""
    s = system.state
    curr_seg = system.timeline_engine.get_current_segment()
    video_url = None
    broll_layout = "NONE"
    script_text = ""
    seg_title = ""
    if curr_seg:
        script_text = curr_seg.script_text
        seg_title = curr_seg.title
        broll_layout = curr_seg.broll_layout
        video_url = curr_seg.video_url
        if not video_url and curr_seg.video_clip_id:
            clip = system.video_manager.get_clip(curr_seg.video_clip_id)
            if clip:
                video_url = clip.video_url

        if not video_url:
            if seg_title.startswith("2") or "Cận Cảnh" in seg_title or "Chất Vải" in seg_title:
                video_url = "/assets/videos/1.mp4"
            elif seg_title.startswith("3") or "Mặc Thử" in seg_title or "Form" in seg_title:
                video_url = "/assets/videos/2.mp4"
            elif seg_title.startswith("4") or "Chốt Đơn" in seg_title or "Flash" in seg_title or "CTA" in seg_title:
                video_url = "/assets/videos/3.mp4"
            else:
                video_url = "/assets/videos/video1.mp4"
            broll_layout = "FULL_SCREEN"

    # Resolve active & pinned product from queue engine
    active_prod = system.queue_engine.queue.get_active_product()
    pinned_prod = system.queue_engine.queue.get_pinned_product()

    # Product Queue serialization
    queue_dto = []
    total_revenue_vnd = 0
    total_orders_paid = 0
    total_cart_opens = 0
    total_clicks = 0
    total_impressions = 0

    for p in system.queue_engine.queue.products:
        p_price = p.current_selling_price_vnd
        p_stock = p.available_stock
        m = p.metrics
        total_revenue_vnd += m.revenue_vnd
        total_orders_paid += m.orders_paid
        total_cart_opens += m.derived_cart_opens
        total_clicks += m.derived_clicks
        total_impressions += m.impressions

        queue_dto.append({
            "product_id": p.product_id,
            "name": p.name,
            "category": p.category,
            "base_price_vnd": p.base_price_vnd,
            "price_vnd": p_price,
            "stock": p_stock,
            "is_pinned": p.is_pinned,
            "is_active": p.is_active,
            "lifecycle_state": p.lifecycle_state.value,
            "presentation_state": p.presentation_state.value,
            "commerce_state": p.commerce_state.value,
            "inventory_state": p.inventory_state.value,
            "discount_percent": p.active_discount_percent,
            "thumbnail_url": p.content.thumbnail_url if p.content else "",
            "metrics": p.metrics.funnel_summary,
        })

    pinned_dto = None
    if pinned_prod:
        pinned_dto = {
            "product_id": pinned_prod.product_id,
            "name": pinned_prod.name,
            "base_price_vnd": pinned_prod.base_price_vnd,
            "price_vnd": pinned_prod.current_selling_price_vnd,
            "floor_price_vnd": pinned_prod.floor_price_vnd,
            "stock": pinned_prod.available_stock,
            "discount_percent": pinned_prod.active_discount_percent,
            "thumbnail_url": pinned_prod.content.thumbnail_url if pinned_prod.content else "",
            "is_flash_sale": pinned_prod.commerce_state.value == "FLASH_SALE",
        }

    active_price = active_prod.current_selling_price_vnd if active_prod else s.price
    active_name = active_prod.name if active_prod else s.product_name
    active_stock = active_prod.available_stock if active_prod else s.stock
    active_discount = active_prod.active_discount_percent if active_prod else int(s.discount_percent)

    return {
        "show_id": s.show_id,
        "live_status": s.live_status.value,
        "show_mode": s.show_mode.value,
        "operating_mode": system.policy_guard.operating_mode,
        "scene_name": s.scene_name,
        "current_product_id": active_prod.product_id if active_prod else s.current_product_id,
        "product_name": active_name,
        "price": active_price,
        "stock": active_stock,
        "discount_percent": active_discount,
        "current_scene": s.current_scene.value,
        "scene_payload": s.scene_payload,
        "mc_state": s.mc_state.value,
        "current_mc_action_id": s.current_mc_action_id,
        "mc_position": s.mc_position,
        "mc_floating_mode": s.mc_floating_mode,
        "assistant_state": s.assistant_state.value,
        "current_audio_action_id": s.current_audio_action_id,
        "active_action_owners": system.director.get_active_owners(),
        "current_segment_title": seg_title,
        "current_segment_script": script_text,
        "current_segment_video_url": video_url,
        "current_segment_broll_layout": broll_layout,
        "pinned_product": pinned_dto,
        "product_queue": queue_dto,
        "flash_timer_enabled": bool(getattr(system.timeline_engine, "_flash_timer_config", None) and system.timeline_engine._flash_timer_config.enabled),
        "sequencer_enabled": bool(getattr(system, "product_sequencer", None) and system.product_sequencer.is_running),
        "allow_simulations": bool(
            getattr(system, "config", None)
            and system.config.allow_simulations
            and not (s.live_status.value == "LIVE" and not system.config.debug)
        ),
        "visual_verified": is_visual_output_verified(),
        "version": getattr(getattr(system, "config", None), "version", "4.4.1"),
        "funnel_metrics": {
            "impressions": total_impressions,
            "derived_clicks": total_clicks,
            "derived_cart_opens": total_cart_opens,
            "orders_paid": total_orders_paid,
            "revenue_vnd": total_revenue_vnd,
            "conversion_rate_pct": round((total_orders_paid / total_impressions * 100), 2) if total_impressions > 0 else 0.0,
            "source": "REAL_OR_SIMULATED",
            "confidence": 1.0 if total_impressions > 0 else 0.0,
        },
        "studio_config": s.studio_config,
        "audio_telemetry": {
            "foreground_audio_owner": getattr(system.audio_director, "foreground_owner", None) if hasattr(system, "audio_director") else None,
            "foreground_audio_bus": getattr(system.audio_director, "foreground_bus", None) if hasattr(system, "audio_director") else None,
            "bus_volumes": getattr(system.audio_mixer, "current_gains", {"VIDEO": 1.0, "MUSIC": 0.3, "MC": 1.0}) if hasattr(system, "audio_mixer") else {"VIDEO": 1.0, "MUSIC": 0.3, "MC": 1.0},
            "music_current_track": getattr(system.music_engine, "current_track_title", "Nhạc Trendy") if hasattr(system, "music_engine") else "Nhạc Trendy",
            "envelope": {
                "attack_ms": 200,
                "release_ms": 500,
            },
        },
        "catalog": [
            {
                "product_id": p.product_id,
                "name": p.name,
                "base_price": p.base_price,
                "total_stock": p.total_stock,
            }
            for p in system.product_engine._products.values()
        ],
    }


def get_action_inspector_dto() -> Dict[str, Any]:
    """Action Inspector DTO (Invariant 48)."""
    return {
        "active_owners": system.director.get_active_owners(),
        "queue_counts": {
            dom.value: system.director.get_queue_size(dom) for dom in ActionDomain
        },
        "resume_queues": {
            dom.value: [
                {
                    "action_id": item.action_id,
                    "action_type": item.action_type,
                    "priority": int(item.priority),
                    "ttl_seconds": item.ttl_seconds,
                    "requested_at": item.requested_at,
                }
                for item in system.director._resume_queues[dom].get_all()
            ]
            for dom in ActionDomain
        },
    }


async def handle_switch_product(product_id: str) -> Dict[str, Any]:
    """
    Switch active product in catalog.
    Unified with Commerce QueueEngine & Gateway to ensure /api/state and Dashboard stay 100% synchronized.
    """
    try:
        # Check existence first (BUG-02)
        queue_prod = None
        if hasattr(system, "queue_engine") and system.queue_engine:
            queue_prod = system.queue_engine.queue.get_product(product_id)

        legacy_exists = product_id in system.product_engine._products

        if not queue_prod and not legacy_exists:
            return {
                "status": "error",
                "code": 404,
                "message": f"Sản phẩm '{product_id}' không tồn tại trong hệ thống.",
            }

        # 1. Update queue_engine (primary engine used by Live Dashboard & /api/state)
        if queue_prod:
            await handle_commerce_activate({"product_id": product_id, "operator_approved": True})

        # 2. Update legacy product_engine if product exists there or sync from queue_engine
        if legacy_exists:
            system.state = system.product_engine.set_active_product(product_id, system.state)
        elif queue_prod:
            # Sync product into product_engine on-the-fly to maintain backward compatibility
            from autolive.domain.products.product import Product as LegacyProduct, SKUVariant
            variants = [
                SKUVariant(
                    sku_id=v.sku_id,
                    size=getattr(v, "size", "M"),
                    color=getattr(v, "color", "Đen"),
                    stock=v.stock,
                    price=float(v.price_vnd),
                )
                for v in queue_prod.variants
            ] if queue_prod.variants else []
            legacy_p = LegacyProduct(
                product_id=queue_prod.product_id,
                name=queue_prod.name,
                base_price=float(queue_prod.base_price_vnd),
                variants=variants,
            )
            system.product_engine.add_product(legacy_p)
            system.state = system.product_engine.set_active_product(product_id, system.state)

        # 3. Notify OBS layer 1 text update via Gateway
        action = ActionRequest.create(
            action_type="UPDATE_INPUT",
            domain=ActionDomain.OBS,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={
                "input": "LED_PRODUCT_NAME",
                "settings": {"text": system.state.product_name},
            },
        )
        await system.gateway.submit_and_execute(action)
        return {
            "status": "success",
            "code": 200,
            "product_name": system.state.product_name,
            "product_id": product_id,
            "message": f"Đã chuyển sản phẩm hoạt động sang '{system.state.product_name}'",
        }
    except Exception as e:
        logger.error(f"Error in handle_switch_product: {e}")
        return {"status": "error", "code": 500, "message": str(e)}


async def handle_manual_override(req: ManualOverrideRequest) -> Dict[str, Any]:
    """
    Manual override via Director with priority_bypass (Invariant 37, A6, GS-15).
    """
    domain = ActionDomain(req.domain)
    # If priority_bypass is asserted, action_type MUST be OPERATOR_MANUAL_OVERRIDE (Invariant A6)
    action_type = "OPERATOR_MANUAL_OVERRIDE"
    action = ActionRequest.create(
        action_type=action_type,
        domain=domain,
        priority=AudioPriority.CRITICAL_ORDER,
        payload={"text": req.text, "custom_intent": req.action_type, "duration_s": 0.04, "operator_id": req.operator_id},
        priority_bypass=True,
    )
    decision = await system.gateway.submit_and_execute(action, priority_bypass=True)
    logger.info(f"Operator '{req.operator_id}' executed manual override: {req.action_type}")
    return {
        "status": "success",
        "action_id": action.action_id,
        "verdict": decision.verdict.value,
    }


async def handle_emergency_stop() -> Dict[str, Any]:
    """Emergency stop via LiveDirector (Invariant 38, GS-10)."""
    from autolive.infrastructure.activity_logger import record_system_activity
    cancelled = system.director.emergency_stop()
    system.timeline_engine.stop()
    system.state = system.show_engine.pause_show(system.state)

    record_system_activity(
        actor="SHOP_OWNER",
        action_type="EMERGENCY_STOP",
        user_action_label="Kích hoạt DỪNG KHẨN CẤP toàn bộ phiên Live",
        system_reaction=f"Đã hủy {len(cancelled)} hành động, ngắt toàn bộ âm thanh và tạm dừng timeline",
        payload={"cancelled_actions": cancelled},
        state_mutation={"live_status": system.state.live_status.value},
        http_status=200,
    )
    return {"status": "emergency_stop_executed", "cancelled_actions": cancelled}


async def handle_inject_event(req: EventInjectionRequest) -> Dict[str, Any]:
    """Inject simulated event into TikTok adapter -> EventBus."""
    evt_type = EventType(req.event_type)
    if evt_type == EventType.COMMENT:
        evt = await system.tiktok_adapter.send_comment(req.user_name, req.text)
    elif evt_type == EventType.GIFT:
        evt = await system.tiktok_adapter.send_gift(req.user_name, req.gift_name or "Rose", req.diamond_count)
    elif evt_type == EventType.ORDER:
        evt = await system.tiktok_adapter.send_order(req.user_name, system.state.product_name, req.quantity, req.total_amount or system.state.price)
    else:
        evt = NormalizedEvent.create(evt_type, EventSourceType.OPERATOR, {"user_name": req.user_name, "text": req.text})
        await system.event_bus.publish(evt)

    return {"status": "event_injected", "event_id": evt.event_id, "event_type": evt.event_type.value}


def get_video_clips_dto() -> List[Dict[str, Any]]:
    """Return all available B-Roll video clips."""
    return [
        {
            "clip_id": c.clip_id,
            "name": c.name,
            "file_path": c.file_path,
            "duration_s": c.duration_s,
            "start_offset_s": c.start_offset_s,
            "end_offset_s": c.end_offset_s or c.duration_s,
            "effective_duration": c.effective_duration,
            "broll_layout": c.broll_layout.value if hasattr(c.broll_layout, "value") else str(c.broll_layout),
            "product_id": c.product_id,
            "description": c.description,
        }
        for c in system.video_manager.get_all_clips()
    ]


def get_timeline_dto() -> List[Dict[str, Any]]:
    """Return all timeline script segments."""
    curr = system.timeline_engine.get_current_segment()
    curr_id = curr.segment_id if curr else None
    return [
        {
            "segment_id": s.segment_id,
            "title": s.title,
            "script_text": s.script_text,
            "duration_s": s.duration_s,
            "video_clip_id": s.video_clip_id,
            "broll_layout": s.broll_layout,
            "is_active": (s.segment_id == curr_id),
        }
        for s in system.timeline_engine.get_all_segments()
    ]


def handle_trim_clip(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Trim video start/end."""
    clip_id = payload.get("clip_id", "")
    start_s = float(payload.get("start_s", 0.0))
    end_s = float(payload.get("end_s", 0.0))
    updated = system.video_manager.trim_clip(clip_id, start_s, end_s)
    if updated:
        return {"status": "success", "effective_duration": updated.effective_duration}
    return {"status": "error", "message": f"Clip '{clip_id}' not found"}


def handle_update_timeline_script(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update live script segments."""
    from autolive.engines.timeline_engine import TimelineSegment
    raw_segments = payload.get("segments", [])
    prod_name = payload.get("product_name")
    prod_price = payload.get("price")
    prod_discount = payload.get("discount_percent")

    if prod_name:
        # Sync product engine
        p = system.product_engine.get_product(system.state.current_product_id or "SKU_POLO_01")
        if p:
            system.product_engine.update_product(
                product_id=p.product_id,
                name=prod_name,
                base_price=float(prod_price or p.base_price),
                discount_percent=int(prod_discount or 0),
            )
            eff_price = float(prod_price or p.base_price) * (1.0 - (int(prod_discount or 0) / 100.0))
            system.state = system.state.with_product_update(
                product_id=p.product_id,
                name=prod_name,
                price=eff_price,
                stock=p.total_stock,
                promotion_id=f"promo_{p.product_id}",
                discount_percent=float(prod_discount or 0),
            )

    new_segments = [
        TimelineSegment(
            segment_id=s.get("segment_id", f"seg_{i+1}"),
            title=s.get("title", f"Phần {i+1}"),
            script_text=s.get("script_text", ""),
            duration_s=float(s.get("duration_s", 3.0)),
            video_clip_id=s.get("video_clip_id"),
            video_url=s.get("video_url"),
            broll_layout=s.get("broll_layout", "FULL_SCREEN" if s.get("video_url") or s.get("video_clip_id") else "NONE"),
        )
        for i, s in enumerate(raw_segments)
    ]
    if new_segments:
        system.timeline_engine.set_segments(new_segments)
        return {"status": "success", "total_segments": len(new_segments)}
    return {"status": "error", "message": "No valid segments provided"}


def handle_generate_campaign(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    1-Click AI Campaign & Veo 3 Video Prompt Generator.
    """
    from autolive.engines.campaign_generator import CampaignTone, HostPersona
    product_name = payload.get("product_name", "Sản phẩm cao cấp")
    price = float(payload.get("price", 299000.0))
    discount_percent = int(payload.get("discount_percent", 30))
    key_features = payload.get("key_features", "")
    tone_str = payload.get("tone", "VIRAL_GENZ")
    tone = CampaignTone(tone_str) if tone_str in CampaignTone.__members__ else CampaignTone.VIRAL_GENZ
    persona_str = payload.get("persona", "MAI_LINH")
    persona = HostPersona(persona_str) if persona_str in HostPersona.__members__ else HostPersona.MAI_LINH

    plan = system.campaign_generator.generate_campaign(
        product_name=product_name,
        price=price,
        discount_percent=discount_percent,
        tone=tone,
        persona=persona,
        key_features=key_features,
    )

    return {
        "status": "success",
        "campaign_id": plan.campaign_id,
        "product_name": plan.product_name,
        "base_price": plan.base_price,
        "discount_price": plan.discount_price,
        "discount_percent": plan.discount_percent,
        "tone": plan.tone.value,
        "persona": plan.persona.value,
        "persona_name": plan.persona_name,
        "selling_points": plan.selling_points,
        "segments": [
            {
                "segment_index": s.segment_index,
                "title": s.title,
                "segment_type": s.segment_type,
                "script_vietnamese": s.script_vietnamese,
                "veo3_prompt": s.veo3_prompt,
                "recommended_duration_s": s.recommended_duration_s,
                "broll_layout": s.broll_layout,
                "video_file_name": s.video_file_name,
                "video_url": s.video_url,
                "trim_start_s": s.trim_start_s,
                "trim_end_s": s.trim_end_s,
                "is_auto_trimmed": s.is_auto_trimmed,
            }
            for s in plan.segments
        ],
    }


async def handle_load_industry_preset(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Nạp bộ kịch bản mẫu theo ngành hàng (Bài Toán 2 & 3 — Lộ Trình Bước 3).
    Cho phép người dùng chọn ngành hàng và nhận ngay campaign + timeline đầy đủ
    mà không cần điền bất kỳ thông tin nào thêm.
    """
    from autolive.engines.campaign_generator import INDUSTRY_PRESETS, CampaignTone, HostPersona
    from autolive.engines.timeline_engine import TimelineSegment

    industry = payload.get("industry", "fashion").lower()
    preset = INDUSTRY_PRESETS.get(industry)
    if not preset:
        available = list(INDUSTRY_PRESETS.keys())
        return {
            "status": "error",
            "message": f"Ngành hàng '{industry}' chưa được hỗ trợ. Có sẵn: {available}",
        }

    # Generate campaign from preset config
    tone = CampaignTone(preset["tone"])
    persona = HostPersona(preset["persona"])

    plan = system.campaign_generator.generate_campaign(
        product_name=preset["product_name"],
        price=preset["price"],
        discount_percent=preset["discount_percent"],
        tone=tone,
        persona=persona,
        key_features=preset["key_features"],
    )

    # Map segment_type to OBS scenes
    obs_scene_map = {
        "HOOK": "SCENE_MAIN",
        "BODY_CLOSEUP": "SCENE_BROLL",
        "BODY_MODEL": "SCENE_BROLL",
        "CTA": "SCENE_MAIN",
    }

    # Push the generated scripts directly into the live timeline
    new_segments = [
        TimelineSegment(
            segment_id=f"preset_{industry}_seg_{seg.segment_index}",
            title=seg.title,
            script_text=seg.script_vietnamese,
            script_variants=tuple(seg.script_variants) if seg.script_variants else (),
            duration_s=seg.recommended_duration_s,
            video_clip_id=None,
            video_url=seg.video_url,
            broll_layout=seg.broll_layout,
            obs_scene_name=obs_scene_map.get(seg.segment_type, "SCENE_MAIN"),
        )
        for seg in plan.segments
    ]
    system.timeline_engine.set_segments(new_segments)

    # Synchronize queue & active pinned product with preset (P2-02)
    preset_prod_id = f"SKU_{industry.upper()}_PRESET"
    base_vnd = int(preset["price"])
    disc_vnd = int(plan.discount_price)

    from autolive.domain.models.live_product import LiveProduct
    from autolive.domain.models.product_variant import ProductVariant
    from autolive.domain.models.product_content import ProductContent
    from autolive.domain.models.product_script import ProductScript
    from autolive.domain.models.enums import ProductLifecycleState

    preset_prod = LiveProduct(
        product_id=preset_prod_id,
        name=preset["product_name"],
        category=preset.get("label", "Tổng hợp"),
        base_price_vnd=base_vnd,
        floor_price_vnd=int(base_vnd * 0.5),
        variants=[
            ProductVariant(
                sku_id=f"{preset_prod_id}_V1",
                sku_code=f"{industry.upper()}-STD",
                variant_name=preset["product_name"],
                price_vnd=base_vnd,
                discount_price_vnd=disc_vnd,
                stock=20,
                size="Tiêu chuẩn",
                color="Mặc định",
            )
        ],
        content=ProductContent(
            thumbnail_url="/assets/images/polo.jpg",
        ),
        script=ProductScript(
            hook_script=plan.segments[0].script_vietnamese if plan.segments else "",
            feature_script=preset.get("key_features", ""),
            tryon_script=plan.segments[1].script_vietnamese if len(plan.segments) > 1 else "",
            fomo_cta_script=plan.segments[-1].script_vietnamese if len(plan.segments) > 3 else "",
        ),
        lifecycle_state=ProductLifecycleState.READY,
        active_discount_percent=preset["discount_percent"],
    )
    try:
        existing = system.queue_engine.queue.get_product(preset_prod_id)
        if not existing:
            await system.queue_engine.enqueue_product(preset_prod)

        # Dispatch PIN & ACTIVATE through Control Plane with explicit operator approval
        act_pin = ActionRequest.create(
            action_type="PIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": preset_prod_id, "operator_approved": True},
        )
        await system.gateway.submit_and_execute(act_pin)

        act_act = ActionRequest.create(
            action_type="ACTIVATE_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": preset_prod_id, "operator_approved": True},
        )
        await system.gateway.submit_and_execute(act_act)
    except Exception as e:
        logger.warning(f"Could not auto-pin preset product in queue via Gateway: {e}")

    logger.info(
        f"Industry preset '{industry}' loaded: {plan.product_name}, "
        f"{len(new_segments)} segments pushed to timeline."
    )

    return {
        "status": "success",
        "industry": industry,
        "campaign_id": plan.campaign_id,
        "product_name": plan.product_name,
        "base_price": plan.base_price,
        "discount_price": plan.discount_price,
        "discount_percent": plan.discount_percent,
        "tone": plan.tone.value,
        "persona": plan.persona.value,
        "persona_name": plan.persona_name,
        "selling_points": plan.selling_points,
        "total_segments_loaded": len(new_segments),
        "segments": [
            {
                "segment_index": s.segment_index,
                "title": s.title,
                "script_vietnamese": s.script_vietnamese,
                "recommended_duration_s": s.recommended_duration_s,
                "broll_layout": s.broll_layout,
            }
            for s in plan.segments
        ],
        "message": (
            f"✅ Đã nạp bộ kịch bản ngành '{preset['label']}' thành công! "
            f"MC {plan.persona_name} sẽ giới thiệu {plan.product_name} "
            f"với {len(new_segments)} phân đoạn kịch bản tự động."
        ),
    }


def handle_auto_trim_video(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Auto-trims uploaded Veo 3 video (up to 10s) to fit timeline segment.
    """
    clip_id = payload.get("clip_id", "clip_user_veo3")
    video_name = payload.get("video_name", "Veo 3 Generated Video")
    raw_duration_s = float(payload.get("raw_duration_s", 10.0))
    target_duration_s = float(payload.get("target_duration_s", 4.5))
    layout = payload.get("broll_layout", "FULL_SCREEN")

    from autolive.engines.video_manager import VideoClip, BRollLayout
    effective_clip = VideoClip(
        clip_id=clip_id,
        name=video_name,
        file_path=payload.get("file_path", f"/assets/videos/{clip_id}.mp4"),
        duration_s=raw_duration_s,
        start_offset_s=0.0,
        end_offset_s=min(raw_duration_s, target_duration_s),
        broll_layout=BRollLayout(layout) if layout in BRollLayout.__members__ else BRollLayout.FULL_SCREEN,
        description=f"Auto-trimmed from {raw_duration_s}s Veo 3 output to {min(raw_duration_s, target_duration_s)}s",
    )
    system.video_manager.add_clip(effective_clip)
    return {
        "status": "success",
        "clip_id": effective_clip.clip_id,
        "effective_duration": effective_clip.effective_duration,
        "message": f"Auto-trimmed video from {raw_duration_s}s to {effective_clip.effective_duration}s ready for Director!",
    }


async def handle_obs_status() -> Dict[str, Any]:
    """Get OBS Studio connection and stream status."""
    is_conn = system.obs_client.is_connected
    curr_scene = await system.obs_client.get_current_program_scene()
    stream_stat = await system.obs_client.get_stream_status()
    return {
        "connected": is_conn,
        "current_scene": curr_scene,
        "stream_status": stream_stat,
    }


async def handle_obs_connect(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Connect to OBS WebSocket v5."""
    from autolive.app.config import AppConfig
    cfg = AppConfig()
    host = payload.get("host") or cfg.obs_host
    port = int(payload.get("port") or cfg.obs_port)
    password = payload.get("password") if payload.get("password") is not None else cfg.obs_password
    success = await system.obs_client.connect(host=host, port=port, password=password)
    curr_scene = await system.obs_client.get_current_program_scene()
    return {
        "status": "success" if success else "error",
        "connected": success,
        "current_scene": curr_scene,
        "message": f"Kết nối OBS Studio tại {host}:{port} {'thành công!' if success else 'thất bại. Vui lòng kiểm tra OBS WebSocket v5 Server (Cổng 4455).'}",
    }


async def handle_obs_switch_scene(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Switch scene in OBS Studio via ExecutionGateway."""
    scene_name = payload.get("scene_name", "LIVE_MAIN")
    action = ActionRequest.create(
        action_type="SET_SCENE",
        domain=ActionDomain.OBS,
        priority=AudioPriority.CRITICAL_ORDER,
        payload={"scene": scene_name},
    )
    decision = await system.gateway.submit_and_execute(action)
    success = decision.verdict in (ActionVerdict.EXECUTE_NOW, ActionVerdict.INTERRUPT_AND_EXECUTE)
    return {
        "status": "success" if success else "error",
        "scene_name": scene_name,
        "message": f"Đã chuyển cảnh OBS sang: {scene_name}",
    }


async def handle_obs_toggle_stream(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Start or stop live streaming in OBS Studio via ExecutionGateway."""
    action_type = "START_STREAM" if payload.get("action") == "start" else "STOP_STREAM"
    action = ActionRequest.create(
        action_type=action_type,
        domain=ActionDomain.OBS,
        priority=AudioPriority.CRITICAL_ORDER,
        payload=payload,
    )
    decision = await system.gateway.submit_and_execute(action)
    stream_stat = await system.obs_client.get_stream_status()
    success = decision.verdict in (ActionVerdict.EXECUTE_NOW, ActionVerdict.INTERRUPT_AND_EXECUTE)
    return {
        "status": "success" if success else "error",
        "action": action_type,
        "stream_status": stream_stat,
    }


async def handle_obs_auto_setup() -> Dict[str, Any]:
    """1-Click Zero-Friction OBS Auto-Setup and Launcher with Hardened Password Protection."""
    from autolive.app.config import AppConfig
    from autolive.integrations.obs.auto_setup import setup_and_launch_obs
    cfg = AppConfig()

    # 1. Check if OBS is already running and connect directly
    connected = False
    try:
        connected = await system.obs_client.connect(host=cfg.obs_host, port=cfg.obs_port, password=cfg.obs_password)
    except Exception:
        connected = False

    if connected:
        auth_token = cfg.api_key or ""
        try:
            from autolive.app.main import SERVER_AUTH_TOKEN
            auth_token = SERVER_AUTH_TOKEN
        except Exception:
            pass

        overlay_url = "http://localhost:8000/mc-overlay.html?v=9.0"
        if auth_token:
            overlay_url = f"http://localhost:8000/mc-overlay.html?token={auth_token}&v=9.0"

        await system.obs_client.set_current_program_scene("LIVE_MAIN")
        await system.obs_client.set_input_settings("SCMD_AI_MC_OVERLAY", {
            "url": overlay_url,
            "restart_when_active": False,
            "fps": 60,
            "width": 1080,
            "height": 1920
        })
        if hasattr(system.obs_client, "fit_browser_source_to_canvas"):
            await system.obs_client.fit_browser_source_to_canvas("SCMD_AI_MC_OVERLAY")
        if hasattr(system.obs_client, "refresh_browser_source"):
            await system.obs_client.refresh_browser_source("SCMD_AI_MC_OVERLAY")
        if hasattr(system.obs_client, "start_virtual_cam"):
            await system.obs_client.start_virtual_cam()
        return {
            "status": "success",
            "message": "Đã kết nối và làm mới nguồn OBS Studio (Scene 9:16 + Virtual Camera) thành công!",
            "obs_running": True,
            "websocket_configured": True,
            "scene_configured": True,
            "profile_configured": True,
        }

    # 2. If not running, setup and launch OBS
    res = setup_and_launch_obs(obs_password=cfg.obs_password)
    if res.get("status") == "success":
        import asyncio
        await asyncio.sleep(1.5)
        conn = await system.obs_client.connect(host=cfg.obs_host, port=cfg.obs_port, password=cfg.obs_password)
        if conn:
            if hasattr(system.obs_client, "fit_browser_source_to_canvas"):
                await system.obs_client.fit_browser_source_to_canvas("SCMD_AI_MC_OVERLAY")
            if hasattr(system.obs_client, "refresh_browser_source"):
                await system.obs_client.refresh_browser_source("SCMD_AI_MC_OVERLAY")
            if hasattr(system.obs_client, "start_virtual_cam"):
                await system.obs_client.start_virtual_cam()
    return res



# =====================================================================
# SCMD AUTO LIVE v4.0 COMMERCE CONTROL & TELEMETRY ENDPOINTS
# =====================================================================

async def handle_commerce_pin(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Pin product to live stream video canvas & queue via ExecutionGateway under PolicyGuard supervision."""
    product_id = payload.get("product_id")
    operator_approved = bool(payload.get("operator_approved", False))
    if not product_id:
        return {"status": "error", "code": 400, "message": "Missing product_id"}

    prod = system.queue_engine.queue.get_product(product_id)
    if not prod:
        return {"status": "error", "code": 404, "message": f"Product '{product_id}' not found."}

    # Policy Guard check (B0-02, B0-03)
    eval_res = system.policy_guard.evaluate_pin_proposal(prod)
    if eval_res.decision == PolicyDecision.DENY:
        return {
            "status": "error",
            "decision": "DENY",
            "message": f"Từ chối ghim: {eval_res.reason}",
        }
    if eval_res.decision == PolicyDecision.REQUIRE_OPERATOR_APPROVAL and not operator_approved:
        return {
            "status": "pending_approval",
            "decision": "REQUIRE_OPERATOR_APPROVAL",
            "message": f"Yêu cầu phê duyệt từ Operator: {eval_res.reason}",
            "product_id": product_id,
        }

    try:
        # Use centralized sync_product_pin
        res = await system.sync_product_pin(
            product_id_or_name=product_id,
            payload=payload,
            operator_approved=operator_approved,
        )
        pinned = system.queue_engine.queue.get_pinned_product() or prod
        # Also notify platform highlight
        hl_res = await system.simulated_adapter.request_product_highlight(product_id)

        from autolive.infrastructure.activity_logger import record_system_activity
        record_system_activity(
            actor="SHOP_OWNER",
            action_type="PIN_PRODUCT",
            user_action_label=f"Ghim sản phẩm '{pinned.name}' (Mã: {product_id})",
            system_reaction=f"Đạo diễn AI chấp thuận -> Hiển thị thẻ Highlight Top-Right ({pinned.current_selling_price_vnd:,}đ)",
            payload={"product_id": product_id},
            state_mutation={"pinned_product_id": product_id, "selling_price_vnd": pinned.current_selling_price_vnd},
            http_status=200,
        )

        return {
            "status": "success",
            "decision": eval_res.decision.value,
            "message": f"Đã ghim sản phẩm '{pinned.name}' ({pinned.current_selling_price_vnd:,}đ) lên màn hình Live!",
            "product_id": product_id,
            "platform_capability": hl_res.capability.value,
            "sync_details": res,
        }
    except Exception as e:
        logger.error(f"Failed to pin product {product_id}: {e}")
        return {"status": "error", "message": str(e)}


async def handle_commerce_unpin(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Unpin product from live stream video canvas via ExecutionGateway under PolicyGuard supervision."""
    product_id = payload.get("product_id") or (system.queue_engine.queue.pinned_product_id)
    operator_approved = bool(payload.get("operator_approved", False))
    if not product_id:
        return {"status": "error", "message": "No active pinned product to unpin"}

    prod = system.queue_engine.queue.get_product(product_id)
    if prod:
        eval_res = system.policy_guard.evaluate_unpin_proposal(prod)
        if eval_res.decision == PolicyDecision.DENY:
            return {
                "status": "error",
                "decision": "DENY",
                "message": f"Từ chối gỡ ghim: {eval_res.reason}",
            }
        if eval_res.decision == PolicyDecision.REQUIRE_OPERATOR_APPROVAL and not operator_approved:
            return {
                "status": "pending_approval",
                "decision": "REQUIRE_OPERATOR_APPROVAL",
                "message": f"Yêu cầu phê duyệt từ Operator: {eval_res.reason}",
                "product_id": product_id,
            }

    try:
        action = ActionRequest.create(
            action_type="UNPIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": product_id, "operator_approved": operator_approved},
        )
        await system.gateway.submit_and_execute(action)

        from autolive.infrastructure.activity_logger import record_system_activity
        prod_name = prod.name if prod else product_id
        record_system_activity(
            actor="SHOP_OWNER",
            action_type="UNPIN_PRODUCT",
            user_action_label=f"Gỡ ghim sản phẩm '{prod_name}' (Mã: {product_id})",
            system_reaction="Đạo diễn AI chấp thuận -> Chuyển thẻ sản phẩm về trạng thái Mini Dormant",
            payload={"product_id": product_id},
            state_mutation={"pinned_product_id": None},
            http_status=200,
        )

        return {
            "status": "success",
            "decision": eval_res.decision.value if prod else "ALLOW",
            "message": f"Đã gỡ ghim sản phẩm '{product_id}' khỏi màn hình Live.",
            "product_id": product_id,
        }
    except Exception as e:
        logger.error(f"Failed to unpin product {product_id}: {e}")
        return {"status": "error", "message": str(e)}


async def handle_commerce_activate(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Activate product as primary pitch focus via ExecutionGateway under PolicyGuard supervision."""
    product_id = payload.get("product_id")
    operator_approved = bool(payload.get("operator_approved", False))
    if not product_id:
        return {"status": "error", "message": "Missing product_id"}

    prod = system.queue_engine.queue.get_product(product_id)
    if not prod:
        return {"status": "error", "message": f"Product '{product_id}' not found."}

    eval_res = system.policy_guard.evaluate_activate_proposal(prod)
    if eval_res.decision == PolicyDecision.DENY:
        return {
            "status": "error",
            "decision": "DENY",
            "message": f"Từ chối kích hoạt sản phẩm: {eval_res.reason}",
        }
    if eval_res.decision == PolicyDecision.REQUIRE_OPERATOR_APPROVAL and not operator_approved:
        return {
            "status": "pending_approval",
            "decision": "REQUIRE_OPERATOR_APPROVAL",
            "message": f"Yêu cầu phê duyệt từ Operator: {eval_res.reason}",
            "product_id": product_id,
        }

    try:
        action = ActionRequest.create(
            action_type="ACTIVATE_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": product_id, "operator_approved": operator_approved},
        )
        await system.gateway.submit_and_execute(action)
        activated = system.queue_engine.queue.get_active_product()
        name = activated.name if activated else product_id

        from autolive.infrastructure.activity_logger import record_system_activity
        record_system_activity(
            actor="SHOP_OWNER",
            action_type="ACTIVATE_PRODUCT",
            user_action_label=f"Kích hoạt tâm điểm kịch bản cho '{name}' (Mã: {product_id})",
            system_reaction=f"Đạo diễn AI chấp thuận -> Chuyển video window và kịch bản thuyết trình sang '{name}'",
            payload={"product_id": product_id},
            state_mutation={"active_product_id": product_id},
            http_status=200,
        )

        return {
            "status": "success",
            "decision": eval_res.decision.value,
            "message": f"Đã chuyển tâm điểm kịch bản sang '{name}'",
            "product_id": product_id,
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_commerce_flash_sale(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Trigger time-limited Flash Sale with PolicyEngineGuard validation via ExecutionGateway."""
    product_id = payload.get("product_id") or (system.queue_engine.queue.active_product_id)
    raw_discount = payload.get("discount_percent", 30)
    duration_s = float(payload.get("duration_s", 180.0))
    operator_approved = bool(payload.get("operator_approved", False))

    prod = system.queue_engine.queue.get_product(product_id)
    if not prod:
        return {"status": "error", "code": 404, "message": f"Product '{product_id}' not found."}

    # Policy Guard check
    eval_res = system.policy_guard.evaluate_flash_sale_proposal(prod, raw_discount, duration_s)
    if eval_res.decision == PolicyDecision.DENY:
        from autolive.infrastructure.activity_logger import record_system_activity
        record_system_activity(
            actor="SHOP_OWNER",
            action_type="FLASH_SALE",
            user_action_label=f"Yêu cầu Flash Sale -{raw_discount}% cho '{prod.name}'",
            system_reaction=f"Policy Guard từ chối: {eval_res.reason}",
            payload=payload,
            http_status=400,
        )
        return {
            "status": "error",
            "code": 400,
            "decision": "DENY",
            "message": f"Từ chối Flash Sale: {eval_res.reason}",
        }
    if eval_res.decision == PolicyDecision.REQUIRE_OPERATOR_APPROVAL and not operator_approved:
        return {
            "status": "pending_approval",
            "decision": "REQUIRE_OPERATOR_APPROVAL",
            "message": f"Yêu cầu phê duyệt từ Operator: {eval_res.reason}",
            "product_id": product_id,
            "proposed_discount_percent": raw_discount,
        }

    try:
        discount = int(float(raw_discount))
        action = ActionRequest.create(
            action_type="APPLY_FLASH_SALE",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={
                "product_id": product_id,
                "discount_percent": discount,
                "duration_s": duration_s,
                "operator_approved": operator_approved,
            },
        )
        await system.gateway.submit_and_execute(action)
        updated = system.queue_engine.queue.get_product(product_id) or prod

        from autolive.infrastructure.activity_logger import record_system_activity
        record_system_activity(
            actor="SHOP_OWNER",
            action_type="FLASH_SALE",
            user_action_label=f"Kích hoạt Flash Sale -{discount}% cho '{updated.name}' ({int(duration_s)}s)",
            system_reaction=f"Đạo diễn AI chấp thuận -> Áp dụng giá ưu đãi {updated.current_selling_price_vnd:,}đ -> Phát còi Deal Alert",
            payload={"product_id": product_id, "discount_percent": discount, "duration_s": duration_s},
            state_mutation={"active_discount_percent": discount, "selling_price_vnd": updated.current_selling_price_vnd},
            http_status=200,
        )

        return {
            "status": "success",
            "decision": eval_res.decision.value,
            "message": f"⚡ Đã kích hoạt Flash Sale -{discount}% cho '{updated.name}' (Giá: {updated.current_selling_price_vnd:,}đ)!",
            "product_id": product_id,
            "new_price_vnd": updated.current_selling_price_vnd,
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_commerce_mode(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Switch operating mode (MANUAL, ASSISTED, AUTONOMOUS)."""
    mode = payload.get("mode", "AUTONOMOUS").upper()
    try:
        system.policy_guard.set_operating_mode(mode)

        from autolive.infrastructure.activity_logger import record_system_activity
        record_system_activity(
            actor="SHOP_OWNER",
            action_type="CHANGE_OPERATING_MODE",
            user_action_label=f"Chuyển chế độ vận hành sang: {mode}",
            system_reaction=f"Hệ thống đã cập nhật Policy Guard sang chế độ '{mode}'",
            payload={"mode": mode},
            state_mutation={"operating_mode": mode},
            http_status=200,
        )

        return {
            "status": "success",
            "mode": mode,
            "message": f"Đã chuyển chế độ vận hành sang: {mode}",
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_simulate_comment(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Inject comment to test AI Sales Director responses (Blocked in active live without debug/allow_simulations)."""
    from autolive.app.config import AppConfig
    cfg = getattr(system, "config", None) or AppConfig()
    is_live = system.state.live_status.value in ("RUNNING", "LIVE")
    if is_live and not (cfg.allow_simulations or cfg.debug):
        logger.warning("⛔ Safety Guardrail: Blocked simulated comment during active live mode.")
        return {
            "status": "error",
            "code": 403,
            "message": "⛔ Safety Guardrail: Tính năng giả lập bình luận bị khóa trong phiên Live thật để bảo vệ luồng tương tác thực.",
        }

    name = payload.get("user_name", "Khách Xem Live")
    msg = payload.get("message", "Shop tư vấn size L giúp mình với ạ")
    from autolive.ports.commerce_port import ViewerCommentEvent
    cmt = ViewerCommentEvent(
        viewer_id="u_sim_test",
        nickname=name,
        message=msg,
        timestamp=0.0,
    )
    decision = await system.sales_director.handle_viewer_comment(cmt)

    from autolive.infrastructure.activity_logger import record_system_activity
    record_system_activity(
        actor="VIEWER",
        action_type="SIMULATE_COMMENT",
        user_action_label=f"Khách hàng '{name}' bình luận: \"{msg}\"",
        system_reaction=f"Đạo diễn AI phản hồi: \"{decision.speech_text if decision else 'Không cần phản hồi'}\" (Quyết định: {decision.decision_type if decision else 'IGNORED'})",
        payload={"user_name": name, "message": msg},
        http_status=200,
    )

    return {
        "status": "success",
        "comment": {"user_name": name, "message": msg},
        "ai_decision": {
            "decision_type": decision.decision_type if decision else "IGNORED",
            "speech_text": decision.speech_text if decision else "Không cần phản hồi",
        } if decision else None,
    }


async def handle_simulate_order(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Simulate confirmed order placement (Blocked in active live to prevent Fake Social Proof)."""
    from autolive.app.config import AppConfig
    cfg = getattr(system, "config", None) or AppConfig()
    is_live = system.state.live_status.value in ("RUNNING", "LIVE")
    if is_live and not (cfg.allow_simulations or cfg.debug):
        logger.warning("⛔ Safety Guardrail: Blocked simulated order (Fake Social Proof) during active live mode.")
        return {
            "status": "error",
            "code": 403,
            "message": "⛔ Safety Guardrail: Tính năng giả lập đơn hàng (Fake Social Proof) bị khóa trong phiên Live thật.",
        }

    prod_id = payload.get("product_id") or system.queue_engine.queue.active_product_id or "SKU_POLO_01"
    prod = system.queue_engine.queue.get_product(prod_id)
    if not prod:
        return {
            "status": "error",
            "code": 404,
            "message": f"Sản phẩm '{prod_id}' không tồn tại trong danh mục.",
        }

    quantity = payload.get("quantity", 1)
    if not isinstance(quantity, int) or quantity <= 0:
        return {
            "status": "error",
            "code": 400,
            "message": f"Số lượng đơn hàng không hợp lệ ({quantity} <= 0).",
        }

    sku_id = payload.get("sku_id")
    if sku_id:
        variant = prod.get_variant(sku_id)
        if not variant:
            return {
                "status": "error",
                "code": 404,
                "message": f"Mã SKU '{sku_id}' không tồn tại cho sản phẩm '{prod_id}'.",
            }
    else:
        if not prod.variants:
            return {
                "status": "error",
                "code": 404,
                "message": f"Sản phẩm '{prod_id}' không có biến thể SKU nào.",
            }
        variant = prod.variants[0]
        sku_id = variant.sku_id

    if variant.stock < quantity:
        return {
            "status": "error",
            "code": 409,
            "message": f"Tồn kho không đủ cho SKU '{sku_id}' (yêu cầu: {quantity}, còn lại: {variant.stock}).",
        }

    name = payload.get("buyer_name", "Khách Mua Nhanh")
    unit_price = variant.effective_price_vnd
    total_amount = unit_price * quantity

    order = system.simulated_adapter.simulate_order_placement(
        prod_id,
        sku_id,
        buyer_name=name,
        total_amount=total_amount,
    )

    # Decrement stock and record metrics in queue engine safely under engine lock
    record_ok = await system.queue_engine.record_order(prod_id, sku_id, quantity, total_amount)
    if not record_ok:
        return {
            "status": "error",
            "code": 409,
            "message": f"Không thể trừ kho cho đơn hàng (tồn kho có thể đã thay đổi).",
        }

    # Persist order to SQLite WAL ledger if available
    if hasattr(system, "order_ledger_repo") and system.order_ledger_repo:
        try:
            system.order_ledger_repo.record_order(
                order_id=order.order_id,
                session_id=getattr(system.state, "session_id", "LIVE_SESSION_01"),
                product_id=order.product_id,
                sku_id=order.sku_id,
                user_id=f"usr_{order.order_id}",
                user_name=order.buyer_nickname or name,
                quantity=int(order.quantity),
                unit_price_vnd=int(unit_price),
                total_amount_vnd=int(order.total_amount_vnd),
                order_status=order.status or "PAID",
                source="SIMULATION",
            )
        except Exception as e:
            logger.warning(f"Failed to persist simulated order to SQLite ledger: {e}")

    # Trigger celebration sound/speech
    from autolive.domain.events.event_types import EventType, EventSourceType
    from autolive.domain.events.normalized_event import NormalizedEvent
    ev = NormalizedEvent.create(
        event_type=EventType.ORDER,
        source=EventSourceType.TIKTOK,
        payload={"order_id": order.order_id, "user_name": name, "product_name": prod.name if prod else "Sản phẩm", "total_amount": total_amount},
    )
    await system.brain.process_event(ev)

    from autolive.infrastructure.activity_logger import record_system_activity
    record_system_activity(
        actor="VIEWER",
        action_type="SIMULATE_ORDER",
        user_action_label=f"Khách hàng '{name}' chốt đơn: {quantity}x '{prod.name}' ({total_amount:,}đ)",
        system_reaction=f"Đơn hàng #{order.order_id} hợp lệ -> Đã trừ kho {quantity} -> Ghi nhận doanh thu +{total_amount:,}đ -> Kích hoạt pháo hoa ăn mừng",
        payload={"order_id": order.order_id, "product_id": prod_id, "sku_id": sku_id, "quantity": quantity, "total_amount": total_amount},
        state_mutation={"orders_paid_increment": 1, "revenue_increment_vnd": total_amount},
        http_status=200,
    )

    return {
        "status": "success",
        "code": 200,
        "order_id": order.order_id,
        "product_id": prod_id,
        "sku_id": sku_id,
        "quantity": quantity,
        "amount_vnd": total_amount,
        "message": f"🎉 Đơn hàng mới {order.order_id} ({total_amount:,}đ) đã được xác nhận!",
    }


def handle_telemetry_frame_ack(payload: dict) -> dict:
    """Receive Closed-Loop Visual Telemetry Frame ACK from OBS Browser Source."""
    record_telemetry_ack()
    return {
        "status": "success",
        "verified": True,
        "message": "Visual output acknowledged by client.",
    }


# =====================================================================
# CẢI TIẾN 1: Pre-Flight Checklist
# =====================================================================

def handle_preflight_check() -> dict:
    """
    Run 5 non-destructive system checks before starting the live session.
    Returns plain-language Vietnamese results — no tech jargon.
    """
    checks = []

    # 1. OBS connected
    obs_ok = system.obs_client.is_connected
    checks.append({
        "id": "obs",
        "label": "OBS Studio đã kết nối",
        "ok": obs_ok,
        "hint": "Mở OBS và bật WebSocket Server (Tools → WebSocket Server Settings → Port 4455)" if not obs_ok else "",
    })

    # 2. Product pinned and ready
    pinned = system.queue_engine.queue.get_pinned_product()
    active = system.queue_engine.queue.get_active_product()
    product_ok = (pinned is not None or active is not None)
    prod_name = (pinned or active).name if (pinned or active) else ""
    checks.append({
        "id": "product",
        "label": f"Sản phẩm đã sẵn sàng{' — ' + prod_name if prod_name else ''}",
        "ok": product_ok,
        "hint": "Chọn sản phẩm và bấm 'Ghim Sản Phẩm' trước khi bắt đầu live" if not product_ok else "",
    })

    # 3. Timeline has segments loaded
    segments = system.timeline_engine.get_all_segments()
    script_ok = len(segments) > 0
    checks.append({
        "id": "script",
        "label": f"Kịch bản đã được nạp ({len(segments)} phân đoạn)",
        "ok": script_ok,
        "hint": "Chọn ngành hàng hoặc bấm 'Tạo Kịch Bản' để nạp kịch bản trước" if not script_ok else "",
    })

    # 4. Server engine state is initialized and ready (P1-03)
    from autolive.domain.state.show_state import LiveStatus
    _READY_STATES = (LiveStatus.IDLE, LiveStatus.RUNNING, LiveStatus.PAUSED, LiveStatus.DEGRADED, LiveStatus.STOPPED)
    show_ok = system.state.live_status in _READY_STATES
    checks.append({
        "id": "show",
        "label": "Máy chủ Live Engine đã sẵn sàng",
        "ok": show_ok,
        "hint": "" if show_ok else "Máy chủ gặp sự cố — thử khởi động lại ứng dụng",
    })

    # 5. At least one product in the queue
    queue_size = len(system.queue_engine.queue.products)
    queue_ok = queue_size > 0
    checks.append({
        "id": "queue",
        "label": f"Giỏ hàng có sản phẩm ({queue_size} sản phẩm)",
        "ok": queue_ok,
        "hint": "Thêm sản phẩm vào hàng đợi trước khi bắt đầu live" if not queue_ok else "",
    })

    all_clear = all(c["ok"] for c in checks)
    return {
        "status": "success",
        "all_clear": all_clear,
        "checks": checks,
        "message": (
            "✅ Tất cả hệ thống sẵn sàng — có thể bắt đầu live ngay!"
            if all_clear else
            "⚠️ Còn một số mục cần kiểm tra trước khi bắt đầu live."
        ),
    }


# =====================================================================
# CẢI TIẾN 2: Flash Sale Timer Config
# =====================================================================

def handle_flash_timer_config(payload: dict) -> dict:
    """
    Configure or toggle the automatic FOMO flash sale announcement timer.
    POST /api/timeline/flash_timer
    """
    from autolive.engines.timeline_engine import FlashSaleTimerConfig

    enabled = payload.get("enabled", False)
    interval_s = float(payload.get("interval_s", 360.0))
    custom_scripts = payload.get("fomo_scripts")  # optional list of custom strings

    cfg = FlashSaleTimerConfig(
        enabled=enabled,
        interval_s=max(60.0, interval_s),  # minimum 60s to prevent spam
        fomo_scripts=custom_scripts if custom_scripts else None,
    )
    # FlashSaleTimerConfig.fomo_scripts has a default_factory; pass None → use default
    if custom_scripts:
        cfg = FlashSaleTimerConfig(
            enabled=enabled,
            interval_s=max(60.0, interval_s),
            fomo_scripts=custom_scripts,
        )

    system.timeline_engine.configure_flash_sale_timer(cfg)

    return {
        "status": "success",
        "enabled": enabled,
        "interval_s": cfg.interval_s,
        "message": (
            f"✅ Đã bật bộ hẹn giờ Flash Sale — cứ {int(cfg.interval_s // 60)} phút "
            "hệ thống sẽ tự thông báo 1 lần."
            if enabled else
            "⏸️ Đã tắt bộ hẹn giờ Flash Sale tự động."
        ),
    }


# =====================================================================
# CẢI TIẾN 5: Multi-Product Sequencer Config
# =====================================================================

def handle_sequencer_config(payload: dict) -> dict:
    """
    Enable/disable/configure the Multi-Product Sequencer.
    POST /api/sequencer/config
    """
    from autolive.engines.product_sequencer import SequencerConfig

    enabled = payload.get("enabled", False)
    interval_s = float(payload.get("interval_s", 480.0))

    cfg = SequencerConfig(
        enabled=enabled,
        interval_s=max(120.0, interval_s),  # minimum 2 minutes per product
    )

    queue_size = len(system.queue_engine.queue.products)

    if enabled and queue_size < 2:
        return {
            "status": "warning",
            "enabled": False,
            "message": f"⚠️ Cần ít nhất 2 sản phẩm trong hàng đợi để bật Xả Kho Tự Động (hiện có {queue_size}).",
            "queue_size": queue_size,
        }

    # Stop current sequencer before reconfiguring
    system.product_sequencer.stop()
    system.product_sequencer.configure(cfg)
    if enabled:
        system.product_sequencer.start()

    return {
        "status": "success",
        "enabled": enabled,
        "interval_s": cfg.interval_s,
        "queue_size": queue_size,
        "message": (
            f"✅ Đã bật Xả Kho Tự Động — cứ {int(cfg.interval_s // 60)} phút "
            f"hệ thống sẽ tự chuyển sang sản phẩm tiếp theo ({queue_size} sản phẩm trong hàng đợi)."
            if enabled else
            "⏸️ Đã tắt Xả Kho Tự Động."
        ),
    }


async def handle_sequencer_force_rotate() -> dict:
    """Force an immediate product rotation (ignores timer interval)."""
    new_name = await system.product_sequencer.rotate()
    if new_name:
        return {
            "status": "success",
            "new_product": new_name,
            "message": f"✅ Đã chuyển ngay sang sản phẩm: {new_name}",
        }
    return {
        "status": "warning",
        "message": "⚠️ Không có sản phẩm tiếp theo trong hàng đợi để chuyển.",
    }


# =====================================================================
# TIKTOK LIVE REAL-TIME CONNECTOR & WEBHOOK ENDPOINTS
# =====================================================================

async def handle_tiktok_connect(payload: dict) -> dict:
    """
    Connect to a real TikTok Live room by username or room ID.
    POST /api/tiktok/connect
    """
    username = payload.get("username", payload.get("unique_id", ""))
    if not username:
        return {
            "status": "error",
            "message": "Vui lòng nhập tên tài khoản TikTok (ví dụ: @shop_name).",
        }

    success = await system.tiktok_adapter.connect(username)
    info = system.tiktok_adapter.connection_info
    return {
        "status": "success" if success else "error",
        "connected": success,
        "username": info.get("username"),
        "message": (
            f"✅ Đã kết nối thành công với phòng TikTok Live: {info.get('username')}"
            if success else
            f"❌ Không thể kết nối với phòng TikTok Live '{username}'."
        ),
        "info": info,
    }


async def handle_tiktok_disconnect() -> dict:
    """
    Disconnect from the current TikTok Live room.
    POST /api/tiktok/disconnect
    """
    await system.tiktok_adapter.disconnect()
    return {
        "status": "success",
        "connected": False,
        "message": "Đã ngắt kết nối khỏi phòng TikTok Live.",
    }


def handle_tiktok_status() -> dict:
    """
    Get TikTok Live connection status & telemetry.
    GET /api/tiktok/status
    """
    info = system.tiktok_adapter.connection_info
    return {
        "status": "success",
        "connected": info.get("connected", False),
        "info": info,
    }


async def handle_tiktok_webhook(
    payload: dict,
    raw_body: Optional[bytes] = None,
    headers: Optional[dict] = None,
) -> dict:
    """
    Ingest real TikTok Live webhook event (comments, gifts, orders, likes).
    Authenticates HMAC-SHA256 signature when secret is configured or in production mode.
    POST /api/tiktok/webhook
    """
    cfg = getattr(system, "config", None)
    secret_key = getattr(cfg, "tiktok_webhook_secret", None)
    enforce = bool(secret_key or (cfg and not cfg.debug and not cfg.allow_simulations))

    try:
        event = await system.tiktok_adapter.handle_webhook_payload(
            payload=payload,
            raw_body=raw_body,
            headers=headers or {},
            secret_key=secret_key,
            enforce_signature=enforce,
        )
    except PermissionError as pe:
        return {
            "status": "error",
            "code": 401,
            "message": f"⛔ 401 Unauthorized: {pe}",
        }
    except Exception as e:
        return {
            "status": "error",
            "code": 400,
            "message": f"❌ Lỗi xử lý Webhook: {e}",
        }

    if event:
        # If product was pinned from TikTok, automatically trigger full S-Live sync
        sync_info = None
        if event.event_type == EventType.PRODUCT_PINNED:
            prod_id = event.payload.get("product_id", "PROD_01")
            try:
                sync_info = await system.sync_product_pin(
                    product_id_or_name=prod_id,
                    payload=event.payload,
                    operator_approved=True,
                )
            except Exception as e:
                logger.warning(f"Failed to auto-sync pinned product '{prod_id}': {e}")

        return {
            "status": "success",
            "event_id": event.event_id,
            "event_type": event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type),
            "message": "Event verified, processed and dispatched to LiveBrain.",
            "sync_info": sync_info,
        }
    return {
        "status": "warning",
        "message": "Payload received but no recognized event type.",
    }


async def handle_tiktok_simulate_pin(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Simulate incoming TikTok Live product pin event.
    POST /api/tiktok/simulate-pin
    """
    product_id = payload.get("product_id", "SKU_POLO_01")
    product_name = payload.get("product_name", "Áo Polo Thể Thao Cao Cấp")
    price = float(payload.get("price", payload.get("price_vnd", 199000.0)))

    # Ingest event to adapter -> EventBus -> LiveBrain
    event = await system.tiktok_adapter.ingest_product_pin(
        product_id=product_id,
        product_name=product_name,
        price=price,
        sku_id=payload.get("sku_id", ""),
        product_url=payload.get("product_url", ""),
    )

    # Trigger complete sync
    sync_res = await system.sync_product_pin(
        product_id_or_name=product_id,
        payload=payload,
        operator_approved=True,
    )

    return {
        "status": "success",
        "event_id": event.event_id,
        "message": f"Đã mô phỏng sự kiện ghim sản phẩm '{product_name}' từ TikTok!",
        "sync_details": sync_res,
    }


# =====================================================================
# VNYAN / 3D AVATAR REAL-TIME ENDPOINTS
# =====================================================================

def handle_vnyan_status() -> dict:
    """
    Get VNyan real-time connection and animation status.
    GET /api/vnyan/status
    """
    status = getattr(system.vnyan_adapter, "status_info", {
        "connected": system.vnyan_adapter.is_connected,
    })
    return {
        "status": "success",
        "info": status,
    }


async def handle_vnyan_trigger(payload: dict) -> dict:
    """
    Trigger real VNyan / 3D Avatar animation gesture or expression via ExecutionGateway.
    POST /api/vnyan/trigger
    """
    action_name = payload.get("action", payload.get("gesture", "GREETING"))
    expression = payload.get("expression")
    params = payload.get("params", {})
    if expression:
        params["expression"] = expression

    action = ActionRequest.create(
        action_type=action_name,
        domain=ActionDomain.MC,
        priority=AudioPriority.CRITICAL_ORDER,
        payload=params,
    )
    decision = await system.gateway.submit_and_execute(action)
    ok = decision.verdict in (ActionVerdict.EXECUTE_NOW, ActionVerdict.INTERRUPT_AND_EXECUTE)

    return {
        "status": "success" if ok else "error",
        "action": action_name,
        "expression": expression,
        "message": f"Đã kích hoạt hoạt ảnh MC: {action_name}",
    }


async def handle_mc_position_config(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Configure Virtual MC floating position and roaming mode.
    POST /api/mc/position
    """
    pos = payload.get("position", "BOTTOM_RIGHT")
    floating = payload.get("floating_mode", "AUTO_ROAM")
    system.state = system.state.with_mc_update(position=pos, floating_mode=floating)
    return {
        "status": "success",
        "mc_position": pos,
        "mc_floating_mode": floating,
        "message": f"Đã cập nhật vị trí MC ảo: {pos} ({floating})",
    }


async def handle_director_scene_config(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Configure AI Live Director Scene state.
    POST /api/director/scene
    """
    from autolive.domain.state.show_state import LiveSceneType
    scene_str = str(payload.get("scene", "NORMAL_LIVE")).upper()
    scene_payload = payload.get("payload", {})
    try:
        scene_enum = LiveSceneType(scene_str)
    except ValueError:
        return {
            "status": "error",
            "error": f"Invalid scene type: {scene_str}. Valid scenes: {[e.value for e in LiveSceneType]}"
        }

    system.state = system.state.with_show_update(current_scene=scene_enum, scene_payload=scene_payload)
    return {
        "status": "success",
        "current_scene": scene_enum.value,
        "scene_payload": scene_payload,
        "message": f"Đã chuyển Director Scene sang: {scene_enum.value}",
    }


async def handle_tiktok_showcase_sync(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    1-Click Zero-Input TikTok Shop Showcase & Live Studio Synchronization.
    POST /api/tiktok/showcase/sync
    """
    from autolive.integrations.tiktok.showcase_sync import TikTokShowcaseSyncService
    from autolive.domain.models.live_product import LiveProduct
    from autolive.domain.models.product_variant import ProductVariant
    from autolive.domain.models.product_content import ProductContent
    from autolive.domain.models.product_script import ProductScript
    from autolive.domain.models.enums import ProductLifecycleState
    from autolive.engines.campaign_generator import CampaignGenerator

    target = payload.get("username") or payload.get("shop_url") or payload.get("target") or "@tiktok_live_shop"
    tone = payload.get("tone", "VIRAL_GENZ")
    persona = payload.get("persona", "MAI_LINH")

    sync_service = TikTokShowcaseSyncService()
    showcase_items = await sync_service.sync_showcase(target)

    campaign_gen = CampaignGenerator()
    synced_products = []

    for item in showcase_items:
        # Generate 4-segment commercial campaign
        plan = campaign_gen.generate_campaign(
            product_name=item.name,
            price=item.base_price_vnd,
            discount_percent=item.discount_percent,
            tone=tone,
            persona=persona,
            key_features=item.features or item.name,
        )

        prod = LiveProduct(
            product_id=item.product_id,
            name=item.name,
            category=item.category,
            base_price_vnd=int(item.base_price_vnd),
            floor_price_vnd=int(item.price_vnd * 0.8),
            variants=[
                ProductVariant(
                    sku_id=f"{item.product_id}_V1",
                    sku_code=f"{item.product_id}-STD",
                    variant_name=item.name,
                    price_vnd=int(item.base_price_vnd),
                    discount_price_vnd=int(item.price_vnd),
                    stock=item.stock,
                    size="Tiêu chuẩn",
                    color="Mặc định",
                )
            ],
            content=ProductContent(
                thumbnail_url=item.thumbnail_url or "/assets/images/polo.jpg",
            ),
            script=ProductScript(
                hook_script=plan.segments[0].script_vietnamese if plan.segments else "",
                feature_script=item.features,
                tryon_script=plan.segments[1].script_vietnamese if len(plan.segments) > 1 else "",
                fomo_cta_script=plan.segments[-1].script_vietnamese if len(plan.segments) > 3 else "",
            ),
            lifecycle_state=ProductLifecycleState.READY,
            active_discount_percent=item.discount_percent,
        )

        existing = system.queue_engine.queue.get_product(item.product_id)
        if not existing:
            await system.queue_engine.enqueue_product(prod)
        else:
            from autolive.domain.models.live_queue import LiveProductQueue
            new_list = [
                prod if p.product_id == item.product_id else p
                for p in system.queue_engine.queue.products
            ]
            system.queue_engine._queue = LiveProductQueue(
                products=new_list,
                active_product_id=system.queue_engine.queue.active_product_id,
                pinned_product_id=system.queue_engine.queue.pinned_product_id,
            )

        synced_products.append({
            "product_id": item.product_id,
            "name": item.name,
            "category": item.category,
            "base_price_vnd": item.base_price_vnd,
            "price_vnd": item.price_vnd,
            "discount_percent": item.discount_percent,
            "stock": item.stock,
            "thumbnail_url": item.thumbnail_url,
            "gallery_urls": getattr(item, "gallery_urls", [item.thumbnail_url]),
            "features": item.features,
            "veo3_prompt": plan.segments[0].veo3_prompt if plan.segments else "",
            "plan": {
                "campaign_id": getattr(plan, "campaign_id", "CAMP_01"),
                "segments": [
                    {
                        "segment_type": s.segment_type,
                        "title": s.title,
                        "script_vietnamese": s.script_vietnamese,
                        "veo3_prompt": s.veo3_prompt,
                        "broll_layout": s.broll_layout,
                    }
                    for s in plan.segments
                ],
            },
        })

    # If first sync, auto-pin the first item and sync timeline
    if synced_products and not system.queue_engine.queue.get_pinned_product():
        first_p = synced_products[0]
        act_pin = ActionRequest.create(
            action_type="PIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": first_p["product_id"], "operator_approved": True},
        )
        await system.gateway.submit_and_execute(act_pin)

    return {
        "status": "success",
        "target": target,
        "synced_count": len(synced_products),
        "products": synced_products,
        "message": f"Đã đồng bộ thành công {len(synced_products)} sản phẩm từ TikTok Showcase '{target}'!",
    }


def handle_tiktok_showcase_status() -> Dict[str, Any]:
    """
    Get current TikTok Showcase sync status.
    GET /api/tiktok/showcase/status
    """
    queue_len = len(system.queue_engine.queue.products)
    pinned = system.queue_engine.queue.get_pinned_product()
    return {
        "status": "success",
        "synced_count": queue_len,
        "pinned_product_id": pinned.product_id if pinned else None,
        "message": "TikTok Showcase Engine active and synchronized.",
    }


def handle_list_product_vaults() -> Dict[str, Any]:
    """
    List all local product vaults.
    GET /api/tiktok/products/vault
    """
    from autolive.integrations.tiktok.product_vault import ProductVaultManager
    vault_mgr = ProductVaultManager()
    vaults = vault_mgr.list_all_vaults()
    return {
        "status": "success",
        "count": len(vaults),
        "vaults": vaults,
    }


def handle_get_product_vault(product_id: str) -> Dict[str, Any]:
    """
    Get details of a specific product vault.
    GET /api/tiktok/products/vault/{product_id}
    """
    from autolive.integrations.tiktok.product_vault import ProductVaultManager
    vault_mgr = ProductVaultManager()
    vault = vault_mgr.get_product_vault(product_id)
    if not vault:
        return {"status": "error", "message": f"Vault for product '{product_id}' not found."}
    return {
        "status": "success",
        "vault": vault,
    }


def handle_list_product_videos(product_id: str) -> Dict[str, Any]:
    """
    List all video assets stored for a product in its vault.
    GET /api/tiktok/products/vault/{product_id}/videos
    """
    from autolive.integrations.tiktok.product_vault import ProductVaultManager
    vault_mgr = ProductVaultManager()
    videos = vault_mgr.list_product_videos(product_id)
    smart_map = vault_mgr.resolve_smart_segment_videos(product_id)
    return {
        "status": "success",
        "product_id": product_id,
        "count": len(videos),
        "videos": videos,
        "smart_segment_mapping": smart_map,
    }


def handle_get_smart_segment_videos(product_id: str) -> Dict[str, Any]:
    """
    Get smart context-aware 4-segment video resolution for a product.
    GET /api/tiktok/products/vault/{product_id}/smart_videos
    """
    from autolive.integrations.tiktok.product_vault import ProductVaultManager
    vault_mgr = ProductVaultManager()
    smart_map = vault_mgr.resolve_smart_segment_videos(product_id)
    return {
        "status": "success",
        "product_id": product_id,
        "smart_segment_mapping": smart_map,
    }


async def handle_multi_product_timeline_sync(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronizes multiple products (each with its 4-phase script and video package)
    into the S-Live Queue and sets up automatic Sequencer rotation.
    POST /api/timeline/multi_product_sync
    """
    from autolive.domain.models.live_product import LiveProduct
    from autolive.domain.models.product_variant import ProductVariant
    from autolive.domain.models.product_content import ProductContent
    from autolive.domain.models.product_script import ProductScript
    from autolive.domain.models.enums import ProductLifecycleState
    from autolive.domain.models.live_queue import LiveProductQueue
    from autolive.engines.timeline_engine import TimelineSegment
    from autolive.engines.product_sequencer import SequencerConfig

    products_data = payload.get("products", [])
    active_product_id = payload.get("active_product_id")

    if not products_data:
        return {"status": "error", "message": "Không có dữ liệu sản phẩm để đồng bộ."}

    updated_products = []
    first_prod_segments = []

    for item in products_data:
        prod_id = item.get("product_id")
        name = item.get("name")
        price = float(item.get("price", 299000))
        discount = int(item.get("discount_percent", 35))
        category = item.get("category", "Thời Trang Nam")
        features = item.get("features", "")
        segments_raw = item.get("segments", [])

        # Extract 4-phase scripts and videos
        hook_script = ""
        feature_script = features
        tryon_script = ""
        fomo_script = ""

        hook_vid = None
        broll_vid = None
        tryon_vid = None
        cta_vid = None

        from autolive.integrations.tiktok.product_vault import ProductVaultManager
        vault_mgr = ProductVaultManager()
        smart_map = vault_mgr.resolve_smart_segment_videos(prod_id)

        default_sample_videos = {
            1: "/assets/videos/video1.mp4",
            2: "/assets/videos/1.mp4",
            3: "/assets/videos/2.mp4",
            4: "/assets/videos/3.mp4",
        }

        resolved_segments = []
        for seg in segments_raw:
            idx = seg.get("segment_index", 1)
            txt = seg.get("script_text", "")
            raw_vid = seg.get("video_url")

            # Eliminate dead blob URLs and resolve permanent server HTTP URL
            effective_vid = None
            if raw_vid and not str(raw_vid).startswith("blob:") and (str(raw_vid).startswith("/") or str(raw_vid).startswith("http")):
                effective_vid = str(raw_vid)
            elif smart_map and smart_map.get(idx) and smart_map[idx].get("video_url"):
                effective_vid = smart_map[idx]["video_url"]
            else:
                effective_vid = default_sample_videos.get(idx, "/assets/videos/video1.mp4")

            if idx == 1:
                hook_script = txt
                hook_vid = effective_vid
            elif idx == 2:
                feature_script = txt or feature_script
                broll_vid = effective_vid
            elif idx == 3:
                tryon_script = txt
                tryon_vid = effective_vid
            elif idx == 4:
                fomo_script = txt
                cta_vid = effective_vid

            resolved_segments.append({
                "segment_index": idx,
                "title": seg.get("title", f"Phân đoạn {idx}"),
                "script_text": txt,
                "duration_s": float(seg.get("duration_s", 5.0)),
                "video_clip_id": seg.get("video_clip_id") or f"clip_{prod_id}_seg_{idx}",
                "video_url": effective_vid,
                "broll_layout": seg.get("broll_layout", "FULL_SCREEN"),
            })

        script_obj = ProductScript(
            hook_script=hook_script,
            feature_script=feature_script,
            tryon_script=tryon_script,
            fomo_cta_script=fomo_script,
        )

        content_obj = ProductContent(
            hook_video_url=hook_vid,
            broll_video_url=broll_vid,
            tryon_video_url=tryon_vid,
            cta_video_url=cta_vid,
            thumbnail_url=item.get("thumbnail_url", "/assets/images/polo.jpg"),
        )

        prod = LiveProduct(
            product_id=prod_id,
            name=name,
            category=category,
            base_price_vnd=int(price),
            floor_price_vnd=int(price * 0.7),
            variants=[
                ProductVariant(
                    sku_id=f"{prod_id}_V1",
                    sku_code=f"{prod_id}-STD",
                    variant_name=name,
                    price_vnd=int(price),
                    discount_price_vnd=int(price * (100 - discount) / 100),
                    stock=item.get("stock", 50),
                    size="Tiêu chuẩn",
                    color="Mặc định",
                )
            ],
            content=content_obj,
            script=script_obj,
            lifecycle_state=ProductLifecycleState.READY,
            active_discount_percent=discount,
        )
        updated_products.append(prod)

        if not first_prod_segments or prod_id == active_product_id:
            first_prod_segments = [
                TimelineSegment(
                    segment_id=f"timeline_{prod_id}_seg_{s['segment_index']}",
                    title=s["title"],
                    script_text=s["script_text"],
                    duration_s=s["duration_s"],
                    video_clip_id=s["video_clip_id"],
                    video_url=s["video_url"],
                    broll_layout=s["broll_layout"],
                    obs_scene_name="SCENE_MAIN" if s["segment_index"] in (1, 4) else "SCENE_BROLL",
                )
                for s in resolved_segments
            ]

    # Save to QueueEngine
    chosen_active = active_product_id or updated_products[0].product_id
    system.queue_engine._queue = LiveProductQueue(
        products=updated_products,
        active_product_id=chosen_active,
        pinned_product_id=chosen_active,
    )

    if first_prod_segments:
        system.timeline_engine.set_segments(first_prod_segments)

    # Enable and start Sequencer if >= 2 products
    if len(updated_products) >= 2 and hasattr(system, "product_sequencer"):
        system.product_sequencer.configure(SequencerConfig(enabled=True, interval_s=60.0))

    return {
        "status": "success",
        "synced_products_count": len(updated_products),
        "active_product_id": chosen_active,
        "sequencer_enabled": len(updated_products) >= 2,
        "message": f"Đã đồng bộ {len(updated_products)} bộ kịch bản và video vào phòng Live thành công!",
    }


def handle_get_tts_voices() -> Dict[str, Any]:
    provider = getattr(system, "tts_provider", None)
    voices = []
    selected_voice = "vi-VN-HoaiMyNeural"
    if provider:
        if hasattr(provider, "get_available_voices"):
            voices = provider.get_available_voices()
        if hasattr(provider, "selected_voice"):
            selected_voice = provider.selected_voice
    return {
        "status": "success",
        "code": 200,
        "selected_voice": selected_voice,
        "voices": voices,
    }


def handle_set_tts_voice(payload: Dict[str, Any]) -> Dict[str, Any]:
    voice_id = payload.get("voice_id", "").strip()
    if not voice_id:
        return {
            "status": "error",
            "code": 400,
            "message": "Thiếu trường 'voice_id' trong yêu cầu.",
        }
    provider = getattr(system, "tts_provider", None)
    if provider and hasattr(provider, "selected_voice"):
        provider.selected_voice = voice_id
    return {
        "status": "success",
        "code": 200,
        "selected_voice": voice_id,
    }


async def handle_tts_synthesize(payload: Dict[str, Any]) -> tuple[bytes, str]:
    """
    Synthesize Vietnamese speech using ResilientTTS (VieNeu ONNX Local + Edge Cloud Fallback).
    Returns (audio_bytes, mime_type).
    """
    text = (payload.get("text") or "").strip()
    if not text:
        return b"", "audio/mpeg"

    voice = payload.get("voice") or payload.get("voice_id")
    provider = getattr(system, "tts_provider", None)
    if not provider:
        return b"", "audio/mpeg"

    try:
        audio_bytes = await provider.synthesize(text=text, voice_id=voice)
        if audio_bytes and audio_bytes.startswith(b"RIFF"):
            mime_type = "audio/wav"
        else:
            mime_type = "audio/mpeg"
        return audio_bytes, mime_type
    except Exception as e:
        logger.error(f"[TTS Route] Synthesis error: {e}")
        return b"", "audio/mpeg"


def handle_get_studio_config() -> Dict[str, Any]:
    """Return active Studio Configuration."""
    return {
        "status": "success",
        "code": 200,
        "studio_config": system.state.studio_config,
    }


def handle_post_studio_config(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Save & update Studio Configuration across all layers.
    Accepts both flat and nested structures.
    """
    if not isinstance(payload, dict):
        return {
            "status": "error",
            "code": 400,
            "message": "Payload cấu hình Studio phải là một JSON Object.",
        }

    # Extract layer2 brand
    l2 = payload.get("layer2", {})
    shop_name = payload.get("shop_name") or (l2.get("shopName") if isinstance(l2, dict) else None)
    shop_slogan = payload.get("shop_slogan") or (l2.get("slogan") if isinstance(l2, dict) else None)
    category_tag = payload.get("category_tag") or (l2.get("categoryTag") if isinstance(l2, dict) else None)
    card_display_mode = payload.get("card_display_mode") or (l2.get("cardMode") if isinstance(l2, dict) else None)

    # Extract layer1 layout
    l1 = payload.get("layer1", {})
    layer1_global_layout = payload.get("layer1_global_layout") or (l1.get("globalLayout") if isinstance(l1, dict) else None)

    # Extract layer3 mc
    l3 = payload.get("layer3", {})
    layer3_mc_enabled = payload.get("layer3_mc_enabled")
    if layer3_mc_enabled is None and isinstance(l3, dict) and "enabled" in l3:
        layer3_mc_enabled = l3["enabled"]
    layer3_mc_position = payload.get("layer3_mc_position") or (l3.get("position") if isinstance(l3, dict) else None)
    layer3_ai_voice = payload.get("layer3_ai_voice") or (l3.get("voiceId") if isinstance(l3, dict) else None)

    # Extract audio bgm
    ab = payload.get("audio_bgm", {})
    audio_bgm_track = payload.get("audio_bgm_track") or (ab.get("track") if isinstance(ab, dict) else None)
    audio_bgm_volume = payload.get("audio_bgm_volume")
    if audio_bgm_volume is None and isinstance(ab, dict) and "volume" in ab:
        audio_bgm_volume = ab["volume"]

    system.state = system.state.with_studio_update(
        shop_name=shop_name,
        shop_slogan=shop_slogan,
        category_tag=category_tag,
        card_display_mode=card_display_mode,
        layer1_global_layout=layer1_global_layout,
        layer3_mc_enabled=layer3_mc_enabled,
        layer3_mc_position=layer3_mc_position,
        layer3_ai_voice=layer3_ai_voice,
        audio_bgm_track=audio_bgm_track,
        audio_bgm_volume=audio_bgm_volume,
    )

    # Also sync MC position slice if specified
    if layer3_mc_position:
        pos_map = {
            "MID_RIGHT": "BOTTOM_RIGHT",
            "MID_LEFT": "BOTTOM_LEFT",
            "MID_CENTER": "CENTER",
        }
        mc_pos = pos_map.get(layer3_mc_position, layer3_mc_position)
        system.state = system.state.with_mc_update(position=mc_pos)

    # Sync voice provider if specified
    if layer3_ai_voice:
        provider = getattr(system, "tts_provider", None)
        if provider and hasattr(provider, "selected_voice"):
            provider.selected_voice = layer3_ai_voice

    return {
        "status": "success",
        "code": 200,
        "message": "Đã lưu và đồng bộ cấu hình Studio thành công!",
        "studio_config": system.state.studio_config,
    }


def handle_sequencer_config(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Configure and update ProductSequencer runtime configuration.
    POST /api/sequencer/config
    """
    from autolive.engines.product_sequencer import SequencerConfig
    if not isinstance(payload, dict):
        return {
            "status": "error",
            "code": 400,
            "message": "Payload phải là JSON Object.",
        }
    enabled = payload.get("enabled", False)
    interval_s = payload.get("interval_s", 480.0)
    try:
        cfg = SequencerConfig(enabled=enabled, interval_s=interval_s)
    except (ValueError, TypeError) as e:
        return {
            "status": "error",
            "code": 400,
            "message": str(e),
        }
    if hasattr(system, "product_sequencer") and system.product_sequencer:
        system.product_sequencer.configure(cfg)
    return {
        "status": "success",
        "code": 200,
        "config": {
            "enabled": cfg.enabled,
            "interval_s": cfg.interval_s,
        },
    }


def handle_sequencer_status() -> Dict[str, Any]:
    """
    Get current ProductSequencer operational status.
    GET /api/sequencer/status
    """
    seq = getattr(system, "product_sequencer", None)
    if not seq:
        return {"status": "success", "enabled": False, "is_running": False}
    return {
        "status": "success",
        "enabled": seq.config.enabled,
        "is_running": seq.is_running,
        "interval_s": seq.config.interval_s,
    }


async def handle_sequencer_rotate() -> Dict[str, Any]:
    """
    Force an immediate product sequence rotation.
    POST /api/sequencer/rotate
    """
    seq = getattr(system, "product_sequencer", None)
    if not seq:
        return {"status": "error", "message": "ProductSequencer is not active."}
    prod_name = await seq.rotate()
    return {
        "status": "success",
        "rotated_product": prod_name,
        "message": f"Đã chuyển luân phiên sang sản phẩm: {prod_name}",
    }


def handle_get_audio_telemetry() -> Dict[str, Any]:
    """
    Get real-time audio orchestration, bus telemetry and mixer envelope states.
    GET /api/audio/telemetry
    """
    dir_tel = {
        "foreground_owner": getattr(system.audio_director, "foreground_owner", None) if hasattr(system, "audio_director") else None,
        "foreground_bus": getattr(system.audio_director, "foreground_bus", None) if hasattr(system, "audio_director") else None,
        "recent_logs": getattr(system.audio_director, "recent_logs", []) if hasattr(system, "audio_director") else [],
    }
    mix_tel = {
        "bus_gains": getattr(system.audio_mixer, "current_gains", {"VIDEO": 1.0, "MUSIC": 0.3, "MC": 1.0}) if hasattr(system, "audio_mixer") else {"VIDEO": 1.0, "MUSIC": 0.3, "MC": 1.0},
        "envelope": {
            "attack_ms": 200,
            "release_ms": 500,
        },
    }
    music_tel = {
        "current_scene": getattr(system.music_engine, "current_scene", "NORMAL_LIVE") if hasattr(system, "music_engine") else "NORMAL_LIVE",
        "license": "ROYALTY_FREE",
        "is_playing": getattr(system.music_engine, "is_playing", False) if hasattr(system, "music_engine") else False,
        "current_track": getattr(system.music_engine, "current_track_info", None) if hasattr(system, "music_engine") else None,
    }
    return {
        "status": "success",
        "audio_director": dir_tel,
        "audio_mixer": mix_tel,
        "music_engine": music_tel,
    }


def handle_get_music_tracks() -> List[Dict[str, Any]]:
    """
    Get list of all seeded royalty-free livestream tracks.
    GET /api/music/tracks
    """
    from autolive.engines.music_library import MusicEngine
    return MusicEngine.TRACKS


def handle_set_music_scene(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Set background music scene and trigger smooth volume / track transition.
    POST /api/music/scene
    """
    scene = payload.get("scene", "NORMAL_LIVE")
    track_id = "track_flash_sale_urgent" if scene == "FLASH_SALE" else ("track_chill_acoustic" if scene == "TRYON" else "track_energetic_intro")
    vol = 0.28 if scene == "FLASH_SALE" else (0.18 if scene == "TRYON" else 0.22)
    if hasattr(system, "music_engine") and system.music_engine:
        try:
            system.music_engine.set_scene(scene)
        except Exception:
            pass
    return {
        "status": "success",
        "scene": scene,
        "track_id": track_id,
        "volume": vol,
    }


def handle_audio_emergency_mute() -> Dict[str, Any]:
    """
    Emergency silence across all audio buses.
    POST /api/audio/mute_all
    """
    if hasattr(system, "music_engine") and system.music_engine:
        system.music_engine.pause()
    if hasattr(system, "audio_mixer") and system.audio_mixer:
        system.audio_mixer.emergency_mute_all()
    return {
        "status": "success",
        "message": "Đã ngắt âm thanh khẩn cấp toàn bộ hệ thống.",
    }


# =====================================================================
# SYSTEM ACTIVITY DIARY ENDPOINTS (Nhật Ký Hoạt Động Hệ Thống)
# =====================================================================

def handle_get_activity_diary(query_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Retrieve real-time activity entries for operator clicks and system responses.
    GET /api/activity/diary
    """
    from autolive.infrastructure.activity_logger import SystemActivityDiary
    diary = SystemActivityDiary.get_instance()
    params = query_params or {}
    limit = int(params.get("limit", 50))
    actor = params.get("actor")
    action_type = params.get("action_type")

    activities = diary.get_recent_activities(limit=limit, actor=actor, action_type=action_type)
    return {
        "status": "success",
        "total": len(activities),
        "activities": activities,
    }


def handle_record_client_activity(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Record client-side user click or interaction into Activity Diary.
    POST /api/activity/diary/record
    """
    from autolive.infrastructure.activity_logger import record_system_activity
    actor = payload.get("actor", "SHOP_OWNER")
    action_type = payload.get("action_type", "UI_INTERACTION")
    label = payload.get("user_action_label", "Thao tác trên giao diện")
    reaction = payload.get("system_reaction", "Đã cập nhật trạng thái UI")
    extra_payload = payload.get("payload", {})
    state_mut = payload.get("state_mutation", {})
    http_status = int(payload.get("http_status", 200))

    entry = record_system_activity(
        actor=actor,
        action_type=action_type,
        user_action_label=label,
        system_reaction=reaction,
        payload=extra_payload,
        state_mutation=state_mut,
        http_status=http_status,
    )
    return {
        "status": "success",
        "entry_id": entry.entry_id,
        "message": "Đã ghi nhận nhật ký hoạt động thành công.",
    }


# =====================================================================
# PRE-FLIGHT READINESS CHECKLIST ENDPOINT (Kiểm Tra Trước Khi Live)
# =====================================================================

async def handle_preflight_check() -> Dict[str, Any]:
    """
    Comprehensive Pre-Flight Readiness Checklist for Autonomous Livestream.
    Evaluates 6 critical components:
    1. OBS Studio WebSocket Connection
    2. Pinned Product
    3. Timeline Script & Video Segments
    4. AutoLive Server State
    5. Product Queue Readiness
    6. Virtual Audio Driver (VB-Cable)
    GET /api/preflight/check
    """
    import time
    from autolive.integrations.audio.auto_setup_audio import verify_and_setup_audio_flow

    # 1. OBS WebSocket Check
    obs_connected = False
    obs_client = getattr(system, "obs_client", None)
    if obs_client and hasattr(obs_client, "is_connected"):
        try:
            obs_connected = bool(obs_client.is_connected())
        except Exception:
            obs_connected = False

    # 2. Pinned Product Check
    pinned_prod = None
    if hasattr(system, "queue_engine") and system.queue_engine and hasattr(system.queue_engine, "queue"):
        pinned_prod = system.queue_engine.queue.get_pinned_product()
    pinned_product_verified = pinned_prod is not None

    # 3. Timeline Segments Check
    timeline_segments_count = 0
    timeline_verified = False
    if hasattr(system, "timeline_engine") and system.timeline_engine:
        segments = getattr(system.timeline_engine, "segments", [])
        timeline_segments_count = len(segments) if segments else 0
        current_seg = system.timeline_engine.get_current_segment()
        timeline_verified = (timeline_segments_count > 0) or (current_seg is not None)

    # 4. Server State Check
    server_state_verified = (system.state is not None)

    # 5. Product Queue Check
    queue_count = 0
    if hasattr(system, "queue_engine") and system.queue_engine and hasattr(system.queue_engine, "queue"):
        queue_count = len(system.queue_engine.queue.products)
    product_queue_verified = queue_count > 0

    # 6. Virtual Audio Driver Check & Auto-Setup (VB-Cable)
    audio_result = await verify_and_setup_audio_flow()
    audio_verified = audio_result.get("status") == "ready"

    checks = {
        "obs_websocket": {
            "verified": obs_connected,
            "status": "ready" if obs_connected else "disconnected",
            "message": "OBS WebSocket đã kết nối thành công." if obs_connected else "Chưa kết nối tới OBS Studio WebSocket."
        },
        "pinned_product": {
            "verified": pinned_product_verified,
            "product_id": pinned_prod.product_id if pinned_prod else None,
            "message": f"Sản phẩm đang ghim: {pinned_prod.name}" if pinned_prod else "Chưa có sản phẩm nào được ghim."
        },
        "timeline_segments": {
            "verified": timeline_verified,
            "total_segments": timeline_segments_count,
            "message": f"Đã nạp {timeline_segments_count} phân đoạn kịch bản video." if timeline_verified else "Chưa có phân đoạn timeline nào."
        },
        "server_state": {
            "verified": server_state_verified,
            "session_id": getattr(system.state, "current_session_id", getattr(system, "session_id", "LIVE_SESSION_01")),
            "message": "Hệ thống máy chủ AutoLive đang sẵn sàng." if server_state_verified else "Trạng thái máy chủ chưa sẵn sàng."
        },
        "product_queue": {
            "verified": product_queue_verified,
            "total_products": queue_count,
            "message": f"Hàng đợi có {queue_count} sản phẩm sẵn sàng." if product_queue_verified else "Hàng đợi sản phẩm đang trống."
        },
        "virtual_audio": {
            "verified": audio_verified,
            "status": audio_result.get("status", "error"),
            "message": audio_result.get("message", "Lỗi kiểm tra thiết bị âm thanh ảo.")
        }
    }

    all_passed = all(item["verified"] for item in checks.values())

    return {
        "status": "success" if all_passed else "warning",
        "code": 200,
        "ready": all_passed,
        "checks": checks,
        "virtual_audio": checks["virtual_audio"],
        "timestamp": time.time(),
    }
