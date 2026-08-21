"""
Application Web Server Entrypoint.
Provides async HTTP REST APIs and serves the Dashboard UI out of the box using Pure Python AsyncIO.
"""

import asyncio
import json
import mimetypes
from pathlib import Path
import os
import logging
import secrets
import hmac
import urllib.parse
from typing import Optional, Dict, Any

from autolive.app.config import AppConfig
from autolive.app.lifecycle import system
from autolive.api.routes import (
    get_show_state_dto,
    get_action_inspector_dto,
    handle_switch_product,
    handle_manual_override,
    handle_emergency_stop,
    handle_inject_event,
    handle_preflight_check,
)
from autolive.api.schemas import ManualOverrideRequest, EventInjectionRequest

from autolive.app.logging_config import setup_system_logging, read_latest_logs, get_session_log_path, _log_shutdown

# Initialize dual-stream rotating file logger and console output
setup_system_logging(app_version="4.6.0")
logger = logging.getLogger("autolive.server")

config = AppConfig()
SERVER_AUTH_TOKEN: str = config.api_key or secrets.token_hex(16)


def json_response(
    data: Dict[str, Any],
    default_status: int = 200,
) -> tuple[int, str, bytes]:
    """Helper to format JSON responses with proper semantic HTTP status codes."""
    status_code = default_status
    if isinstance(data, dict):
        if "code" in data and isinstance(data["code"], int):
            status_code = data["code"]
        elif data.get("status") == "error":
            status_code = 400
            data.setdefault("code", 400)
    return status_code, "application/json", json.dumps(data, ensure_ascii=False).encode("utf-8")


async def handle_http_request(
    path: str,
    method: str,
    body: bytes,
    headers: Optional[Dict[str, str]] = None,
) -> tuple[int, str, bytes]:
    """Pure async HTTP request dispatcher."""
    headers = headers or {}
    # Strip query parameters if present and unquote URL encoding (%2e%2e, %2f, etc.)
    raw_path_without_query = path.split("?")[0]
    clean_path = urllib.parse.unquote(raw_path_without_query)

    # API endpoints
    # 1. Parse JSON body safely for all POST/PUT endpoints
    payload = {}
    if method in ("POST", "PUT", "PATCH") and body:
        try:
            payload = json.loads(body.decode("utf-8"))
            if not isinstance(payload, dict):
                err_resp = {"status": "error", "code": 400, "message": "JSON body phải là một JSON Object (Dictionary)."}
                return 400, "application/json", json.dumps(err_resp, ensure_ascii=False).encode("utf-8")
        except Exception as e:
            logger.warning(f"Malformed JSON in request to '{clean_path}': {e}")
            err_resp = {"status": "error", "code": 400, "message": f"Dữ liệu JSON không hợp lệ: {str(e)}"}
            return 400, "application/json", json.dumps(err_resp, ensure_ascii=False).encode("utf-8")

    if clean_path in ("/api/state", "/api/show/state") and method == "GET":
        data = get_show_state_dto()
        return 200, "application/json", json.dumps(data, ensure_ascii=False).encode("utf-8")

    elif clean_path in ("/api/preflight/check", "/api/preflight") and method == "GET":
        from autolive.api.routes import handle_preflight_check
        data = await handle_preflight_check()
        return json_response(data)

    elif clean_path == "/api/inspector" and method == "GET":
        data = get_action_inspector_dto()
        return 200, "application/json", json.dumps(data, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/product/switch" and method == "POST":
        prod_id = payload.get("product_id", "").strip()
        if not prod_id:
            return json_response({"status": "error", "code": 400, "message": "Thiếu trường 'product_id' trong yêu cầu chuyển sản phẩm."}, default_status=400)
        res = await handle_switch_product(prod_id)
        return json_response(res)

    elif clean_path == "/api/director/override" and method == "POST":
        from autolive.domain.actions.action_types import ActionDomain
        domain_raw = str(payload.get("domain", "AUDIO")).upper().strip()
        valid_domains = [d.value for d in ActionDomain]
        if domain_raw not in valid_domains:
            err_msg = f"Domain '{domain_raw}' không hợp lệ. Các domain hợp lệ gồm: {', '.join(valid_domains)}"
            return json_response({"status": "error", "code": 400, "message": err_msg}, default_status=400)

        req = ManualOverrideRequest(
            action_type=payload.get("action_type", "FORCE_CTA"),
            domain=domain_raw,
            text=payload.get("text", ""),
            operator_id=payload.get("operator_id", "operator_admin"),
        )
        res = await handle_manual_override(req)
        return json_response(res)

    elif clean_path == "/api/show/emergency_stop" and method == "POST":
        res = await handle_emergency_stop()
        return json_response(res)

    elif clean_path == "/api/events/inject" and method == "POST":
        payload = json.loads(body.decode("utf-8")) if body else {}
        req = EventInjectionRequest(
            event_type=payload.get("event_type", "COMMENT"),
            user_name=payload.get("user_name", "Khách Hàng"),
            text=payload.get("text", ""),
            gift_name=payload.get("gift_name"),
            diamond_count=payload.get("diamond_count", 1),
            quantity=payload.get("quantity", 1),
            total_amount=payload.get("total_amount", 0.0),
        )
        res = await handle_inject_event(req)
        return json_response(res)

    elif clean_path == "/api/video/clips" and method == "GET":
        from autolive.api.routes import get_video_clips_dto
        data = get_video_clips_dto()
        return json_response(data)

    elif clean_path == "/api/timeline" and method == "GET":
        from autolive.api.routes import get_timeline_dto
        data = get_timeline_dto()
        return json_response(data)

    elif clean_path == "/api/video/trim" and method == "POST":
        from autolive.api.routes import handle_trim_clip
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_trim_clip(payload)
        return json_response(res)

    elif clean_path == "/api/timeline/update" and method == "POST":
        from autolive.api.routes import handle_update_timeline_script
        payload = json.loads(body.decode("utf-8")) if body else {}
        if not payload:
            return json_response({"status": "error", "code": 400, "message": "Payload rỗng."}, default_status=400)
        res = handle_update_timeline_script(payload)
        return json_response(res)

    elif clean_path == "/api/timeline/multi_product_sync" and method == "POST":
        from autolive.api.routes import handle_multi_product_timeline_sync
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_multi_product_timeline_sync(payload)
        return json_response(res)

    elif clean_path == "/api/campaign/generate" and method == "POST":
        from autolive.api.routes import handle_generate_campaign
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_generate_campaign(payload)
        return json_response(res)

    elif clean_path == "/api/campaign/auto_trim_video" and method == "POST":
        from autolive.api.routes import handle_auto_trim_video
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_auto_trim_video(payload)
        return json_response(res)

    elif clean_path == "/api/campaign/load_preset" and method == "POST":
        from autolive.api.routes import handle_load_industry_preset
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_load_industry_preset(payload)
        return json_response(res)

    elif clean_path == "/api/obs/status" and method == "GET":
        from autolive.api.routes import handle_obs_status
        res = await handle_obs_status()
        return json_response(res)

    elif clean_path == "/api/obs/connect" and method == "POST":
        from autolive.api.routes import handle_obs_connect
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_obs_connect(payload)
        return json_response(res)

    elif clean_path == "/api/obs/scene" and method == "POST":
        from autolive.api.routes import handle_obs_switch_scene
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_obs_switch_scene(payload)
        return json_response(res)

    elif clean_path == "/api/obs/stream" and method == "POST":
        from autolive.api.routes import handle_obs_toggle_stream
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_obs_toggle_stream(payload)
        return json_response(res)

    elif clean_path == "/api/obs/auto_setup" and method == "POST":
        from autolive.api.routes import handle_obs_auto_setup
        res = await handle_obs_auto_setup()
        return json_response(res)

    # TTS Voice Endpoints
    elif clean_path == "/api/tts/voices" and method == "GET":
        from autolive.api.routes import handle_get_tts_voices
        res = handle_get_tts_voices()
        return json_response(res)

    elif clean_path == "/api/studio/config" and method == "GET":
        from autolive.api.routes import handle_get_studio_config
        res = handle_get_studio_config()
        return json_response(res)

    elif clean_path == "/api/studio/config" and method == "POST":
        from autolive.api.routes import handle_post_studio_config
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_post_studio_config(payload)
        return json_response(res)

    elif clean_path == "/api/tts/voice" and method == "POST":
        from autolive.api.routes import handle_set_tts_voice
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_set_tts_voice(payload)
        return json_response(res)

    elif clean_path == "/api/tts/synthesize" and method == "POST":
        try:
            payload = json.loads(body.decode("utf-8")) if body else {}
        except Exception:
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Invalid JSON"}, ensure_ascii=False).encode("utf-8")

        if not isinstance(payload, dict):
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Payload must be a JSON object"}, ensure_ascii=False).encode("utf-8")

        text = payload.get("text")
        if not isinstance(text, str) or not text.strip() or len(text) > 1500:
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Văn bản không hợp lệ hoặc vượt quá 1500 ký tự"}, ensure_ascii=False).encode("utf-8")

        voice = payload.get("voice") or payload.get("voice_id") or "vi-VN-HoaiMyNeural"
        provider = getattr(system, "tts_provider", None)
        if not provider:
            from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider
            provider = EdgeTTSProvider()

        try:
            audio_bytes = await provider.synthesize(text=text, voice_id=voice)
            if not audio_bytes:
                return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Không thể tổng hợp giọng đọc."}, ensure_ascii=False).encode("utf-8")
            mime_type = "audio/wav" if audio_bytes.startswith(b"RIFF") else "audio/mpeg"
            return 200, mime_type, audio_bytes
        except Exception as e:
            return 500, "application/json", json.dumps({"status": "error", "code": 500, "message": str(e)}, ensure_ascii=False).encode("utf-8")

    # Commerce v4.0 Endpoints
    elif clean_path == "/api/commerce/pin" and method == "POST":
        from autolive.api.routes import handle_commerce_pin
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_pin(payload)
        return json_response(res)

    elif clean_path == "/api/commerce/unpin" and method == "POST":
        from autolive.api.routes import handle_commerce_unpin
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_unpin(payload)
        return json_response(res)

    elif clean_path == "/api/commerce/activate" and method == "POST":
        from autolive.api.routes import handle_commerce_activate
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_activate(payload)
        return json_response(res)

    elif clean_path == "/api/commerce/flash_sale" and method == "POST":
        from autolive.api.routes import handle_commerce_flash_sale
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_flash_sale(payload)
        return json_response(res)

    elif clean_path == "/api/commerce/mode" and method == "POST":
        from autolive.api.routes import handle_commerce_mode
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_mode(payload)
        return json_response(res)

    elif clean_path == "/api/commerce/simulate_comment" and method == "POST":
        from autolive.api.routes import handle_simulate_comment
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_simulate_comment(payload)
        return json_response(res)

    elif clean_path == "/api/commerce/simulate_order" and method == "POST":
        from autolive.api.routes import handle_simulate_order
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_simulate_order(payload)
        return json_response(res)

    elif clean_path == "/api/telemetry/frame_ack" and method == "POST":
        from autolive.api.routes import handle_telemetry_frame_ack
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_telemetry_frame_ack(payload)
        return json_response(res)

    # ── CẢI TIẾN 1: Pre-Flight Checklist ─────────────────────────────────────
    elif clean_path == "/api/preflight/check" and method in ("GET", "POST"):
        from autolive.api.routes import handle_preflight_check
        res = handle_preflight_check()
        return json_response(res)

    # ── CẢI TIẾN 2: Flash Sale Timer Config ──────────────────────────────────
    elif clean_path == "/api/timeline/flash_timer" and method == "POST":
        from autolive.api.routes import handle_flash_timer_config
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_flash_timer_config(payload)
        return json_response(res)

    # ── SYSTEM LOGGING ENDPOINTS ─────────────────────────────────────────────
    elif clean_path == "/api/logs/latest" and method == "GET":
        lines_text = read_latest_logs(max_lines=200)
        return json_response({
            "status": "success",
            "session_log": str(get_session_log_path() or "N/A"),
            "lines": lines_text,
        })

    elif clean_path == "/api/logs/session_path" and method == "GET":
        return json_response({
            "status": "success",
            "session_log_path": str(get_session_log_path() or "N/A"),
        })

    # ── SYSTEM ACTIVITY DIARY ENDPOINTS (Nhật Ký Hoạt Động) ─────────────────
    elif clean_path == "/api/activity/diary" and method == "GET":
        from autolive.api.routes import handle_get_activity_diary
        # Parse query params from full path
        query_params = {}
        if "?" in path:
            query_str = path.split("?", 1)[1]
            query_params = dict(urllib.parse.parse_qsl(query_str))
        res = handle_get_activity_diary(query_params)
        return json_response(res)

    elif clean_path == "/api/activity/diary/record" and method == "POST":
        from autolive.api.routes import handle_record_client_activity
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_record_client_activity(payload)
        return json_response(res)

    # ── TTS DIRECT SYNTHESIS ENDPOINT ────────────────────────────────────────
    elif clean_path == "/api/tts/synthesize" and method == "POST":
        try:
            payload = json.loads(body.decode("utf-8")) if body else None
            if not isinstance(payload, dict):
                return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Invalid JSON"}).encode("utf-8")
        except Exception:
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Malformed JSON"}).encode("utf-8")

        text = payload.get("text")
        if not isinstance(text, str) or len(text.strip()) == 0 or len(text) > 1500:
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Invalid text length"}).encode("utf-8")

        voice = payload.get("voice") or payload.get("voice_id")
        from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider
        provider = EdgeTTSProvider()
        try:
            audio_bytes = await provider.synthesize(text=text, voice_id=voice)
            return 200, "audio/mpeg", audio_bytes
        except Exception as e:
            return 500, "application/json", json.dumps({"status": "error", "code": 500, "message": str(e)}).encode("utf-8")

    # ── CẢI TIẾN 5: Multi-Product Sequencer ──────────────────────────────────
    elif clean_path == "/api/sequencer/config" and method == "POST":
        from autolive.api.routes import handle_sequencer_config
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_sequencer_config(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/sequencer/rotate" and method == "POST":
        from autolive.api.routes import handle_sequencer_force_rotate
        res = await handle_sequencer_force_rotate()
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    # ── TIKTOK LIVE REAL-TIME ENDPOINTS ──────────────────────────────────────
    elif clean_path == "/api/tiktok/connect" and method == "POST":
        from autolive.api.routes import handle_tiktok_connect
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_tiktok_connect(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/disconnect" and method == "POST":
        from autolive.api.routes import handle_tiktok_disconnect
        res = await handle_tiktok_disconnect()
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/status" and method == "GET":
        from autolive.api.routes import handle_tiktok_status
        res = handle_tiktok_status()
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/webhook" and method == "POST":
        from autolive.api.routes import handle_tiktok_webhook
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_tiktok_webhook(payload, raw_body=body, headers=headers)
        status_code = int(res.get("code", 200)) if res.get("status") == "error" else 200
        return status_code, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/simulate-pin" and method == "POST":
        from autolive.api.routes import handle_tiktok_simulate_pin
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_tiktok_simulate_pin(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    # ── VNYAN / 3D AVATAR REAL-TIME ENDPOINTS ────────────────────────────────
    elif clean_path == "/api/vnyan/status" and method == "GET":
        from autolive.api.routes import handle_vnyan_status
        res = handle_vnyan_status()
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/vnyan/trigger" and method == "POST":
        from autolive.api.routes import handle_vnyan_trigger
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_vnyan_trigger(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/mc/position" and method == "POST":
        from autolive.api.routes import handle_mc_position_config
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_mc_position_config(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/director/scene" and method == "POST":
        from autolive.api.routes import handle_director_scene_config
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_director_scene_config(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/showcase/sync" and method == "POST":
        from autolive.api.routes import handle_tiktok_showcase_sync
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_tiktok_showcase_sync(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/showcase/status" and method == "GET":
        from autolive.api.routes import handle_tiktok_showcase_status
        res = handle_tiktok_showcase_status()
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/products/vault" and method == "GET":
        from autolive.api.routes import handle_list_product_vaults
        res = handle_list_product_vaults()
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/products/vault/upload_image" and method == "POST":
        import base64
        from autolive.integrations.tiktok.product_vault import ProductVaultManager
        vault_mgr = ProductVaultManager()
        product_id = payload.get("product_id", "")
        img_b64 = payload.get("image_base64", "")
        
        if not product_id or not img_b64:
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Missing product_id or image_base64"}, ensure_ascii=False).encode("utf-8")

        # Strip header if present e.g. data:image/jpeg;base64,...
        if "," in img_b64:
            img_b64 = img_b64.split(",", 1)[1]

        try:
            raw_bytes = base64.b64decode(img_b64)
            save_res = vault_mgr.save_product_image_bytes(product_id, raw_bytes)
            return 200, "application/json", json.dumps(save_res, ensure_ascii=False).encode("utf-8")
        except (ValueError, PermissionError) as pe:
            logger.warning(f"⛔ Security Barrier: Blocked unsafe product_id '{product_id}' in upload_image: {pe}")
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": f"Mã sản phẩm hoặc đường dẫn không hợp lệ: {pe}"}, ensure_ascii=False).encode("utf-8")
        except Exception as e:
            return 500, "application/json", json.dumps({"status": "error", "code": 500, "message": str(e)}, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/products/vault/upload_gallery" and method == "POST":
        import base64
        from autolive.integrations.tiktok.product_vault import ProductVaultManager
        vault_mgr = ProductVaultManager()
        product_id = payload.get("product_id", "")
        images_b64 = payload.get("images", [])
        
        if not product_id or not images_b64:
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Missing product_id or images array"}, ensure_ascii=False).encode("utf-8")

        raw_bytes_list = []
        for img_str in images_b64:
            if "," in img_str:
                img_str = img_str.split(",", 1)[1]
            raw_bytes_list.append(base64.b64decode(img_str))

        try:
            save_res = vault_mgr.save_product_gallery_images(product_id, raw_bytes_list)
            return 200, "application/json", json.dumps(save_res, ensure_ascii=False).encode("utf-8")
        except (ValueError, PermissionError) as pe:
            logger.warning(f"⛔ Security Barrier: Blocked unsafe product_id '{product_id}' in upload_gallery: {pe}")
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": f"Mã sản phẩm hoặc đường dẫn không hợp lệ: {pe}"}, ensure_ascii=False).encode("utf-8")
        except Exception as e:
            return 500, "application/json", json.dumps({"status": "error", "code": 500, "message": str(e)}, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tiktok/products/vault/upload_video" and method == "POST":
        import base64
        from autolive.integrations.tiktok.product_vault import ProductVaultManager
        vault_mgr = ProductVaultManager()
        product_id = payload.get("product_id", "")
        vid_b64 = payload.get("video_base64", "")
        filename = payload.get("filename", "video_1.mp4")
        segment_tag = payload.get("segment_tag")
        
        if not product_id or not vid_b64:
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": "Missing product_id or video_base64"}, ensure_ascii=False).encode("utf-8")

        if "," in vid_b64:
            vid_b64 = vid_b64.split(",", 1)[1]

        try:
            raw_bytes = base64.b64decode(vid_b64)
            save_res = vault_mgr.save_product_video_bytes(product_id, raw_bytes, filename=filename, segment_tag=segment_tag)
            return 200, "application/json", json.dumps(save_res, ensure_ascii=False).encode("utf-8")
        except (ValueError, PermissionError) as pe:
            logger.warning(f"⛔ Security Barrier: Blocked unsafe product_id '{product_id}' in upload_video: {pe}")
            return 400, "application/json", json.dumps({"status": "error", "code": 400, "message": f"Mã sản phẩm hoặc đường dẫn không hợp lệ: {pe}"}, ensure_ascii=False).encode("utf-8")
        except Exception as e:
            return 500, "application/json", json.dumps({"status": "error", "code": 500, "message": str(e)}, ensure_ascii=False).encode("utf-8")

    elif clean_path.startswith("/api/vault/image/") and method == "GET":
        from autolive.integrations.tiktok.product_vault import ProductVaultManager
        vault_mgr = ProductVaultManager()
        subpath = clean_path.split("/api/vault/image/")[1].split("?")[0].strip()
        parts = subpath.split("/")
        prod_id = parts[0]
        fname = parts[1] if len(parts) > 1 and parts[1] else "thumbnail.jpg"
        
        img_path = vault_mgr.get_product_image_path(prod_id, filename=fname)
        if img_path and os.path.exists(img_path):
            with open(img_path, "rb") as f:
                img_data = f.read()
            return 200, "image/jpeg", img_data
        return 404, "text/plain", b"Product image not found in vault"

    elif clean_path.startswith("/api/vault/video/") and method == "GET":
        from autolive.integrations.tiktok.product_vault import ProductVaultManager
        vault_mgr = ProductVaultManager()
        subpath = clean_path.split("/api/vault/video/")[1].split("?")[0].strip()
        parts = subpath.split("/")
        prod_id = parts[0]
        fname = parts[1] if len(parts) > 1 and parts[1] else "video_1.mp4"

        vid_path = vault_mgr.get_product_video_path(prod_id, filename=fname)
        if vid_path and os.path.exists(vid_path):
            mime_type = "video/mp4"
            if vid_path.lower().endswith(".webm"):
                mime_type = "video/webm"
            elif vid_path.lower().endswith(".mov"):
                mime_type = "video/quicktime"
            with open(vid_path, "rb") as f:
                vid_data = f.read()
            return 200, mime_type, vid_data
        return 404, "text/plain", b"Product video not found in vault"

    elif clean_path.startswith("/api/tiktok/products/vault/") and clean_path.endswith("/videos") and method == "GET":
        from autolive.api.routes import handle_list_product_videos
        prod_id = clean_path.split("/api/tiktok/products/vault/")[1].split("/videos")[0].strip()
        res = handle_list_product_videos(prod_id)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path.startswith("/api/tiktok/products/vault/") and clean_path.endswith("/smart_videos") and method == "GET":
        from autolive.api.routes import handle_get_smart_segment_videos
        prod_id = clean_path.split("/api/tiktok/products/vault/")[1].split("/smart_videos")[0].strip()
        res = handle_get_smart_segment_videos(prod_id)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path.startswith("/api/tiktok/products/vault/") and method == "GET":
        from autolive.api.routes import handle_get_product_vault
        prod_id = clean_path.split("/api/tiktok/products/vault/")[1].strip()
        res = handle_get_product_vault(prod_id)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/timeline/multi_product_sync" and method == "POST":
        from autolive.api.routes import handle_multi_product_timeline_sync
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_multi_product_timeline_sync(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tts/synthesize":
        from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider

        text = ""
        voice = None
        if method == "GET":
            parsed = urllib.parse.urlparse(path)
            params = urllib.parse.parse_qs(parsed.query)
            text = params.get("text", [""])[0]
            voice = params.get("voice", [None])[0]
        elif method == "POST":
            payload = json.loads(body.decode("utf-8")) if body else {}
            text = payload.get("text", "")
            voice = payload.get("voice")

        if not text:
            return 400, "text/plain", b"Missing text parameter"

        tts = EdgeTTSProvider()
        try:
            audio_bytes = await tts.synthesize(text=text, voice_id=voice)
            return 200, "audio/mpeg", audio_bytes
        except Exception as e:
            logger.error(f"TTS synthesis API error: {e}")
            return 500, "text/plain", str(e).encode("utf-8")

    # Favicon handler to keep browser console completely clean
    if clean_path == "/favicon.ico":
        return 204, "image/x-icon", b""

    # Static file serving from ui/ (Hardened against Path Traversal)
    resolved_ui_dir = Path(config.ui_dir).resolve()
    file_rel = clean_path.lstrip("/")
    if not file_rel or file_rel == "/":
        file_rel = "index.html"

    try:
        file_path = (resolved_ui_dir / file_rel).resolve()
        # [BẢO MẬT] Ngăn chặn triệt để Path Traversal (/../../)
        if not file_path.is_relative_to(resolved_ui_dir):
            logger.warning(f"⛔ Security Barrier: Chặn nỗ lực Path Traversal '{clean_path}' truy cập ngoài ui_dir")
            return 403, "text/plain", b"403 Forbidden: Access Denied"
    except Exception:
        return 403, "text/plain", b"403 Forbidden: Access Denied"

    if file_path.exists() and file_path.is_file():
        mime, _ = mimetypes.guess_type(str(file_path))
        content = file_path.read_bytes()
        # [BẢO MẬT] Nhúng Session Token an toàn vào trang Dashboard khi tải trang
        if file_rel == "index.html" or file_rel.endswith(".html"):
            try:
                html_str = content.decode("utf-8")
                token_script = f'<script>window.__SCMD_AUTH_TOKEN__ = "{SERVER_AUTH_TOKEN}";</script>'
                if "</head>" in html_str:
                    html_str = html_str.replace("</head>", f"{token_script}\n</head>", 1)
                    content = html_str.encode("utf-8")
            except Exception as e:
                logger.warning(f"Failed to inject auth token into {file_rel}: {e}")
        return 200, mime or "application/octet-stream", content

    return 404, "text/plain", b"404 Not Found"


def is_trusted_origin(origin: str, host: str = "") -> bool:
    """
    SEC-01: Validates whether an Origin header is a trusted local dashboard origin.
    Trusted origins include:
    - Empty / None (same-origin browser navigation, direct socket calls, OBS browser source)
    - "null" (OBS Browser Source / local file iframe / sandboxed viewer)
    - localhost, 127.0.0.1, ::1 on any port
    - Matching the Host header (e.g. 192.168.1.100:8000)
    Untrusted origins (e.g. http://evil.com, https://attacker.org) return False.
    """
    if not origin:
        return True
    if origin == "null":
        return True
    try:
        parsed = urllib.parse.urlparse(origin)
        hostname = (parsed.hostname or "").lower()
        if hostname in ("127.0.0.1", "localhost", "::1"):
            return True
        if host:
            expected_host = host.split(":")[0].lower()
            if hostname == expected_host:
                return True
    except Exception:
        return False
    return False


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    """
    Async socket client connection handler with SEC-01 Authorization & CSRF Security Barrier.
    Eliminates IP-only loopback bypass, enforces origin verification, and restricts CORS.
    """
    try:
        header_lines = []
        while True:
            line = await reader.readline()
            if not line or line == b"\r\n" or line == b"\n":
                break
            header_lines.append(line.decode("latin1").rstrip())

        if not header_lines:
            writer.close()
            await writer.wait_closed()
            return

        request_line = header_lines[0]
        parts = request_line.split()
        if len(parts) < 2:
            writer.close()
            await writer.wait_closed()
            return

        method, path = parts[0], parts[1]

        # Parse request headers
        headers = {}
        for h in header_lines[1:]:
            if ":" in h:
                k, v = h.split(":", 1)
                headers[k.strip().lower()] = v.strip()

        origin = headers.get("origin", "").strip()
        host = headers.get("host", "").strip()
        sec_fetch_site = headers.get("sec-fetch-site", "").lower().strip()
        trusted_origin = is_trusted_origin(origin, host)

        # Handle CORS preflight (OPTIONS)
        if method == "OPTIONS":
            if trusted_origin and origin and origin != "null":
                cors_str = (
                    f"HTTP/1.1 204 No Content\r\n"
                    f"Access-Control-Allow-Origin: {origin}\r\n"
                    f"Vary: Origin\r\n"
                    f"Access-Control-Allow-Credentials: true\r\n"
                    f"Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS\r\n"
                    f"Access-Control-Allow-Headers: Content-Type, X-SCMD-Token, Authorization, Sec-Fetch-Site\r\n"
                    f"Connection: close\r\n\r\n"
                )
                cors_headers = cors_str.encode("latin1")
            else:
                cors_headers = (
                    b"HTTP/1.1 403 Forbidden\r\n"
                    b"Content-Type: text/plain\r\n"
                    b"Connection: close\r\n\r\n"
                    b"403 Forbidden: CORS Origin Not Allowed (SEC-01)"
                )
            writer.write(cors_headers)
            await writer.drain()
            return

        peer = writer.get_extra_info("peername")
        client_ip = peer[0] if peer else "127.0.0.1"

        raw_path_without_query = path.split("?")[0]
        clean_path = urllib.parse.unquote(raw_path_without_query)
        parsed_url = urllib.parse.urlparse(path)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        token_in_query = query_params.get("token", [""])[0]
        token_in_header = headers.get("x-scmd-token", "") or headers.get("authorization", "").replace("Bearer ", "").strip()
        client_token = token_in_header or token_in_query

        # [SEC-01 CSRF PROTECTION] Chặn đứng mọi request cross-site từ tab trình duyệt độc hại
        if sec_fetch_site == "cross-site" or (origin and not trusted_origin):
            logger.warning(
                f"⛔ CSRF Barrier (SEC-01): Chặn request cross-site '{method} {clean_path}' "
                f"từ origin: '{origin}', sec-fetch-site: '{sec_fetch_site}', IP: {client_ip}"
            )
            err_body = json.dumps({
                "status": "error",
                "code": 403,
                "message": "403 Forbidden: Cross-Origin / CSRF Request Blocked (SEC-01).",
            }, ensure_ascii=False).encode("utf-8")
            resp = (
                "HTTP/1.1 403 Forbidden\r\n"
                "Content-Type: application/json; charset=utf-8\r\n"
                f"Content-Length: {len(err_body)}\r\n"
                "Connection: close\r\n\r\n"
            ).encode("latin1")
            writer.write(resp + err_body)
            await writer.drain()
            return

        is_public_webhook = clean_path == "/api/tiktok/webhook"
        is_public_vault_asset = clean_path.startswith("/api/vault/image/") or clean_path.startswith("/api/vault/video/")
        is_public_tts = clean_path == "/api/tts/synthesize"
        
        if not is_public_webhook and not is_public_vault_asset and not is_public_tts and clean_path.startswith("/api/"):
            # SEC-02: Use constant-time comparison to prevent timing attacks
            if not hmac.compare_digest(str(client_token), str(SERVER_AUTH_TOKEN)):
                logger.warning(
                    f"⛔ Security Barrier (SEC-01/02): Chặn request không xác thực '{method} {clean_path}' "
                    f"(Origin: '{origin}', Peer: '{client_ip}')"
                )
                err_body = json.dumps({
                    "status": "error",
                    "code": 403,
                    "message": "403 Forbidden: Yêu cầu header X-SCMD-Token hoặc Authorization: Bearer <token> hợp lệ (SEC-01).",
                }, ensure_ascii=False).encode("utf-8")
                
                cors_origin_line = f"Access-Control-Allow-Origin: {origin}\r\nVary: Origin\r\n" if (trusted_origin and origin and origin != "null") else ""
                resp = (
                    f"HTTP/1.1 403 Forbidden\r\n"
                    f"Content-Type: application/json; charset=utf-8\r\n"
                    f"Content-Length: {len(err_body)}\r\n"
                    f"{cors_origin_line}"
                    f"Connection: close\r\n\r\n"
                ).encode("latin1")
                writer.write(resp + err_body)
                await writer.drain()
                return

        # Parse Content-Length for body reading
        try:
            content_length = int(headers.get("content-length", 0))
        except ValueError:
            content_length = 0

        body = b""
        if content_length > 0:
            body = await reader.readexactly(content_length)

        # Dispatch
        status_code, content_type, response_body = await handle_http_request(path, method, body, headers=headers)

        status_text = {
            200: "OK",
            400: "Bad Request",
            401: "Unauthorized",
            403: "Forbidden",
            404: "Not Found",
            500: "Internal Server Error",
        }.get(status_code, "OK")
        charset_suffix = "; charset=utf-8" if ("text" in content_type or "json" in content_type) else ""
        
        # Dynamic CORS Header (strictly for trusted origin, no wildcard *)
        cors_line = f"Access-Control-Allow-Origin: {origin}\r\nVary: Origin\r\nAccess-Control-Allow-Credentials: true\r\n" if (origin and trusted_origin and origin != "null") else ""

        response_headers = (
            f"HTTP/1.1 {status_code} {status_text}\r\n"
            f"Content-Type: {content_type}{charset_suffix}\r\n"
            f"Content-Length: {len(response_body)}\r\n"
            "Cache-Control: no-cache, no-store, must-revalidate\r\n"
            "Pragma: no-cache\r\n"
            "Expires: 0\r\n"
            f"{cors_line}"
            "Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS\r\n"
            "Access-Control-Allow-Headers: Content-Type, X-SCMD-Token, Authorization, Sec-Fetch-Site\r\n"
            "Connection: close\r\n\r\n"
        ).encode("latin1")

        writer.write(response_headers + response_body)
        await writer.drain()

    except Exception as e:
        logger.error(f"Error handling HTTP connection: {e}", exc_info=True)
        try:
            err_json = json.dumps({"status": "error", "code": 500, "message": f"Máy chủ gặp sự cố nội bộ: {str(e)}"}, ensure_ascii=False).encode("utf-8")
            err_headers = (
                f"HTTP/1.1 500 Internal Server Error\r\n"
                f"Content-Type: application/json; charset=utf-8\r\n"
                f"Content-Length: {len(err_json)}\r\n"
                f"Connection: close\r\n\r\n"
            ).encode("latin1")
            writer.write(err_headers + err_json)
            await writer.drain()
        except Exception:
            pass
    finally:
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass



async def start_server():
    """Start standalone web server."""
    # Launch background timeline engine
    system.timeline_engine.start()

    # [CẢI TIẾN 2] Configure flash sale timer on startup (disabled by default — safe opt-in)
    from autolive.engines.timeline_engine import FlashSaleTimerConfig
    system.timeline_engine.configure_flash_sale_timer(
        FlashSaleTimerConfig(enabled=False, interval_s=360.0)
    )

    # [CẢI TIẾN 5] Start sequencer only if queue already has ≥2 products
    # (disabled by default — operator must explicitly enable via API)
    queue_size = len(system.queue_engine.queue.products)
    if queue_size >= 2:
        logger.info(
            f"[Server] {queue_size} products in queue. "
            "ProductSequencer ready — enable via POST /api/sequencer/config"
        )

    server = await asyncio.start_server(handle_client, config.host, config.port)
    addrs = ", ".join(str(sock.getsockname()) for sock in server.sockets)
    logger.info(f"AI Auto Live Commerce Platform running on http://localhost:{config.port} (Sockets: {addrs})")
    logger.info(f"Open http://localhost:{config.port} in your browser to access the Live Control Dashboard.")

    async with server:
        await server.serve_forever()



def main():
    """Main entrypoint for scmd-live CLI script."""
    try:
        asyncio.run(start_server())
    except (KeyboardInterrupt, SystemExit):
        _log_shutdown("OPERATOR_KEYBOARD_INTERRUPT")
    except Exception as e:
        logger.critical(f"Fatal server crash: {e}", exc_info=True)
        _log_shutdown(f"FATAL_CRASH: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
