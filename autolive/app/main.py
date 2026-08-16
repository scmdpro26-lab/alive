"""
Application Web Server Entrypoint.
Provides async HTTP REST APIs and serves the Dashboard UI out of the box using Pure Python AsyncIO.
"""

import asyncio
import json
import mimetypes
import os
from pathlib import Path
import logging

from autolive.app.config import AppConfig
from autolive.app.lifecycle import system
from autolive.api.routes import (
    get_show_state_dto,
    get_action_inspector_dto,
    handle_switch_product,
    handle_manual_override,
    handle_emergency_stop,
    handle_inject_event,
)
from autolive.api.schemas import ManualOverrideRequest, EventInjectionRequest

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("autolive.server")

config = AppConfig()


async def handle_http_request(path: str, method: str, body: bytes) -> tuple[int, str, bytes]:
    """Pure async HTTP request dispatcher."""
    # Strip query parameters if present
    clean_path = path.split("?")[0]

    # API endpoints
    if clean_path == "/api/state" and method == "GET":
        data = get_show_state_dto()
        return 200, "application/json", json.dumps(data, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/inspector" and method == "GET":
        data = get_action_inspector_dto()
        return 200, "application/json", json.dumps(data, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/product/switch" and method == "POST":
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_switch_product(payload.get("product_id", ""))
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/director/override" and method == "POST":
        payload = json.loads(body.decode("utf-8")) if body else {}
        req = ManualOverrideRequest(
            action_type=payload.get("action_type", "FORCE_CTA"),
            domain=payload.get("domain", "AUDIO"),
            text=payload.get("text", ""),
            operator_id=payload.get("operator_id", "operator_admin"),
        )
        res = await handle_manual_override(req)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/show/emergency_stop" and method == "POST":
        res = await handle_emergency_stop()
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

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
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/video/clips" and method == "GET":
        from autolive.api.routes import get_video_clips_dto
        data = get_video_clips_dto()
        return 200, "application/json", json.dumps(data, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/timeline" and method == "GET":
        from autolive.api.routes import get_timeline_dto
        data = get_timeline_dto()
        return 200, "application/json", json.dumps(data, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/video/trim" and method == "POST":
        from autolive.api.routes import handle_trim_clip
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_trim_clip(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/timeline/update" and method == "POST":
        from autolive.api.routes import handle_update_timeline_script
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_update_timeline_script(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/campaign/generate" and method == "POST":
        from autolive.api.routes import handle_generate_campaign
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_generate_campaign(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/campaign/auto_trim_video" and method == "POST":
        from autolive.api.routes import handle_auto_trim_video
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_auto_trim_video(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/obs/status" and method == "GET":
        from autolive.api.routes import handle_obs_status
        res = await handle_obs_status()
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/obs/connect" and method == "POST":
        from autolive.api.routes import handle_obs_connect
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_obs_connect(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/obs/scene" and method == "POST":
        from autolive.api.routes import handle_obs_switch_scene
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_obs_switch_scene(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/obs/stream" and method == "POST":
        from autolive.api.routes import handle_obs_toggle_stream
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_obs_toggle_stream(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/obs/auto_setup" and method == "POST":
        from autolive.api.routes import handle_obs_auto_setup
        res = await handle_obs_auto_setup()
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    # Commerce v4.0 Endpoints
    elif clean_path == "/api/commerce/pin" and method == "POST":
        from autolive.api.routes import handle_commerce_pin
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_pin(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/commerce/unpin" and method == "POST":
        from autolive.api.routes import handle_commerce_unpin
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_unpin(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/commerce/activate" and method == "POST":
        from autolive.api.routes import handle_commerce_activate
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_activate(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/commerce/flash_sale" and method == "POST":
        from autolive.api.routes import handle_commerce_flash_sale
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_flash_sale(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/commerce/mode" and method == "POST":
        from autolive.api.routes import handle_commerce_mode
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_commerce_mode(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/commerce/simulate_comment" and method == "POST":
        from autolive.api.routes import handle_simulate_comment
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_simulate_comment(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/commerce/simulate_order" and method == "POST":
        from autolive.api.routes import handle_simulate_order
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = await handle_simulate_order(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/telemetry/frame_ack" and method == "POST":
        from autolive.api.routes import handle_telemetry_frame_ack
        payload = json.loads(body.decode("utf-8")) if body else {}
        res = handle_telemetry_frame_ack(payload)
        return 200, "application/json", json.dumps(res, ensure_ascii=False).encode("utf-8")

    elif clean_path == "/api/tts/synthesize":
        import urllib.parse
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

    # Static file serving from ui/
    ui_dir = Path(config.ui_dir)
    file_rel = clean_path.lstrip("/")
    if not file_rel or file_rel == "/":
        file_rel = "index.html"

    file_path = ui_dir / file_rel
    if file_path.exists() and file_path.is_file():
        mime, _ = mimetypes.guess_type(str(file_path))
        content = file_path.read_bytes()
        return 200, mime or "application/octet-stream", content

    return 404, "text/plain", b"404 Not Found"


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    """Async socket client connection handler."""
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

        # Parse Content-Length for POST requests
        content_length = 0
        for h in header_lines[1:]:
            if h.lower().startswith("content-length:"):
                try:
                    content_length = int(h.split(":", 1)[1].strip())
                except ValueError:
                    content_length = 0

        body = b""
        if content_length > 0:
            body = await reader.readexactly(content_length)

        # Dispatch
        status_code, content_type, response_body = await handle_http_request(path, method, body)

        status_text = {200: "OK", 400: "Bad Request", 404: "Not Found", 500: "Internal Server Error"}.get(status_code, "OK")
        # Add charset only for text and json
        charset_suffix = "; charset=utf-8" if ("text" in content_type or "json" in content_type) else ""
        response_headers = (
            f"HTTP/1.1 {status_code} {status_text}\r\n"
            f"Content-Type: {content_type}{charset_suffix}\r\n"
            f"Content-Length: {len(response_body)}\r\n"
            f"Cache-Control: no-cache, no-store, must-revalidate\r\n"
            f"Pragma: no-cache\r\n"
            f"Expires: 0\r\n"
            f"Access-Control-Allow-Origin: *\r\n"
            f"Access-Control-Allow-Methods: GET, POST, OPTIONS\r\n"
            f"Access-Control-Allow-Headers: Content-Type\r\n"
            f"Connection: close\r\n\r\n"
        ).encode("latin1")

        writer.write(response_headers + response_body)
        await writer.drain()

    except Exception as e:
        logger.error(f"Error handling HTTP connection: {e}", exc_info=True)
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

    server = await asyncio.start_server(handle_client, config.host, config.port)
    addrs = ", ".join(str(sock.getsockname()) for sock in server.sockets)
    logger.info(f"AI Auto Live Commerce Platform running on http://localhost:{config.port} (Sockets: {addrs})")
    logger.info(f"Open http://localhost:{config.port} in your browser to access the Live Control Dashboard.")

    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(start_server())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Server stopped by operator.")
