"""
Automatic OBS Studio Setup & 1-Click Zero-Friction Launcher.
Auto-configures OBS WebSocket v5 and injects pre-configured 9:16 Live Scenes.
"""

import json
import logging
import os
import shutil
import subprocess
import time
import uuid
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


def get_obs_appdata_dir() -> Path:
    appdata = os.environ.get("APPDATA", "")
    return Path(appdata) / "obs-studio"


def find_obs_executable() -> Optional[str]:
    """Find OBS Studio executable on the system."""
    candidates = [
        r"D:\obs-studio\bin\64bit\obs64.exe",
        r"C:\Program Files\obs-studio\bin\64bit\obs64.exe",
        r"C:\Program Files (x86)\obs-studio\bin\64bit\obs64.exe",
        r"E:\obs-studio\bin\64bit\obs64.exe",
        r"D:\Program Files\obs-studio\bin\64bit\obs64.exe",
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c

    # Search Desktop shortcut
    desktop_lnk = os.path.expanduser(r"~\Desktop\123\OBS Studio.lnk")
    if os.path.isfile(desktop_lnk):
        try:
            with open(desktop_lnk, "rb") as f:
                data = f.read()
                import re
                for match in re.finditer(b"([A-Za-z]:\\\\[a-zA-Z0-9_ \\-\\.\\\\]+obs64\\.exe)", data):
                    exe = match.group(1).decode("utf-8", errors="ignore")
                    if os.path.isfile(exe):
                        return exe
        except Exception:
            pass

    return None


def clear_obs_crash_locks():
    """Clear .sentinel crash detection files to avoid Safe Mode prompts."""
    obs_dir = get_obs_appdata_dir()
    sentinel_dir = obs_dir / ".sentinel"
    if sentinel_dir.is_dir():
        try:
            for item in sentinel_dir.iterdir():
                if item.is_file():
                    item.unlink(missing_ok=True)
            logger.info("Cleared OBS .sentinel crash locks successfully.")
        except Exception as e:
            logger.warning(f"Could not clear .sentinel: {e}")


def auto_configure_obs_websocket() -> bool:
    """Enables OBS WebSocket Server on port 4455 with zero password authentication."""
    obs_dir = get_obs_appdata_dir()
    ws_dir = obs_dir / "plugin_config" / "obs-websocket"
    ws_dir.mkdir(parents=True, exist_ok=True)
    config_file = ws_dir / "config.json"

    cfg = {
        "alerts_enabled": False,
        "auth_required": False,
        "first_load": False,
        "server_enabled": True,
        "server_password": "",
        "server_port": 4455,
    }

    try:
        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
        logger.info(f"Auto-configured OBS WebSocket on port 4455 in {config_file}")
        return True
    except Exception as e:
        logger.error(f"Failed to write OBS WebSocket config: {e}")
        return False


def generate_scmd_scene_collection() -> bool:
    """Creates a ready-to-broadcast 9:16 vertical Scene Collection in OBS Studio."""
    obs_dir = get_obs_appdata_dir()
    scenes_dir = obs_dir / "basic" / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    scene_file = scenes_dir / "SCMD_Auto_Live.json"

    browser_uuid = str(uuid.uuid4())
    main_scene_uuid = str(uuid.uuid4())
    product_scene_uuid = str(uuid.uuid4())
    flash_scene_uuid = str(uuid.uuid4())
    countdown_scene_uuid = str(uuid.uuid4())

    collection = {
        "name": "SCMD_Auto_Live",
        "current_scene": "LIVE_MAIN",
        "current_program_scene": "LIVE_MAIN",
        "scene_order": [
            {"name": "LIVE_MAIN"},
            {"name": "PRODUCT_DETAIL"},
            {"name": "FLASH_SALE"},
            {"name": "COUNTDOWN"},
        ],
        "sources": [
            {
                "id": "browser_source",
                "name": "SCMD_AI_MC_OVERLAY",
                "uuid": browser_uuid,
                "versioned_id": "browser_source",
                "settings": {
                    "url": "http://localhost:8000/mc-overlay.html",
                    "width": 1080,
                    "height": 1920,
                    "fps": 60,
                    "reroute_audio": True,
                    "restart_when_active": True,
                    "css": "body { background-color: rgba(0, 0, 0, 0); margin: 0px auto; overflow: hidden; }",
                },
                "muted": False,
                "volume": 1.0,
            },
            {
                "id": "scene",
                "name": "LIVE_MAIN",
                "uuid": main_scene_uuid,
                "versioned_id": "scene",
                "settings": {
                    "id_counter": 1,
                    "custom_size": False,
                    "items": [
                        {
                            "name": "SCMD_AI_MC_OVERLAY",
                            "source_uuid": browser_uuid,
                            "visible": True,
                            "locked": False,
                            "id": 1,
                            "pos": {"x": 0.0, "y": 0.0},
                            "scale": {"x": 1.0, "y": 1.0},
                            "bounds_type": 0,
                        }
                    ],
                },
            },
            {
                "id": "scene",
                "name": "PRODUCT_DETAIL",
                "uuid": product_scene_uuid,
                "versioned_id": "scene",
                "settings": {
                    "id_counter": 1,
                    "custom_size": False,
                    "items": [
                        {
                            "name": "SCMD_AI_MC_OVERLAY",
                            "source_uuid": browser_uuid,
                            "visible": True,
                            "locked": False,
                            "id": 1,
                            "pos": {"x": 0.0, "y": 0.0},
                            "scale": {"x": 1.0, "y": 1.0},
                            "bounds_type": 0,
                        }
                    ],
                },
            },
            {
                "id": "scene",
                "name": "FLASH_SALE",
                "uuid": flash_scene_uuid,
                "versioned_id": "scene",
                "settings": {
                    "id_counter": 1,
                    "custom_size": False,
                    "items": [
                        {
                            "name": "SCMD_AI_MC_OVERLAY",
                            "source_uuid": browser_uuid,
                            "visible": True,
                            "locked": False,
                            "id": 1,
                            "pos": {"x": 0.0, "y": 0.0},
                            "scale": {"x": 1.0, "y": 1.0},
                            "bounds_type": 0,
                        }
                    ],
                },
            },
            {
                "id": "scene",
                "name": "COUNTDOWN",
                "uuid": countdown_scene_uuid,
                "versioned_id": "scene",
                "settings": {
                    "id_counter": 1,
                    "custom_size": False,
                    "items": [
                        {
                            "name": "SCMD_AI_MC_OVERLAY",
                            "source_uuid": browser_uuid,
                            "visible": True,
                            "locked": False,
                            "id": 1,
                            "pos": {"x": 0.0, "y": 0.0},
                            "scale": {"x": 1.0, "y": 1.0},
                            "bounds_type": 0,
                        }
                    ],
                },
            },
        ],
        "resolution": {"x": 1080, "y": 1920},
        "version": 1,
    }

    try:
        with open(scene_file, "w", encoding="utf-8") as f:
            json.dump(collection, f, indent=2, ensure_ascii=False)
        logger.info(f"Generated SCMD_Auto_Live 9:16 Scene Collection in {scene_file}")

        # Set as active collection in global.ini
        global_ini = obs_dir / "global.ini"
        if global_ini.is_file():
            try:
                content = global_ini.read_text(encoding="utf-8-sig", errors="ignore")
                lines = content.splitlines()
                new_lines = []
                has_sc = False
                for line in lines:
                    if line.startswith("SceneCollection=") or line.startswith("SceneCollectionFile="):
                        if not has_sc:
                            new_lines.append("SceneCollection=SCMD_Auto_Live")
                            new_lines.append("SceneCollectionFile=SCMD_Auto_Live")
                            has_sc = True
                    else:
                        new_lines.append(line)
                if not has_sc:
                    new_lines.append("SceneCollection=SCMD_Auto_Live")
                    new_lines.append("SceneCollectionFile=SCMD_Auto_Live")
                global_ini.write_text("\n".join(new_lines), encoding="utf-8")
            except Exception as ge:
                logger.warning(f"Could not update global.ini SceneCollection: {ge}")

        return True
    except Exception as e:
        logger.error(f"Failed to generate SCMD scene collection: {e}")
        return False


def setup_and_launch_obs() -> Dict[str, Any]:
    """1-Click Complete Auto Setup and Launch for OBS Studio."""
    # 1. Clear crash lock sentinel files
    clear_obs_crash_locks()

    # 2. Auto-configure WebSocket
    ws_ok = auto_configure_obs_websocket()

    # 3. Auto-generate 9:16 Scene Collection
    scene_ok = generate_scmd_scene_collection()

    # 4. Find OBS Executable
    obs_exe = find_obs_executable()
    if not obs_exe:
        return {
            "status": "warning",
            "message": "Đã tự động cấu hình xong Scene 9:16 và WebSocket cho OBS! Vui lòng mở OBS Studio từ màn hình Desktop.",
            "websocket_configured": ws_ok,
            "scene_configured": scene_ok,
            "obs_running": False,
        }

    # 5. Launch OBS in Foreground Interactive Session
    try:
        obs_dir = os.path.dirname(obs_exe)
        p = subprocess.Popen(
            [obs_exe, "--collection", "SCMD_Auto_Live", "--disable-missing-files-check"],
            cwd=obs_dir,
            shell=False,
        )
        logger.info(f"Launched OBS Studio PID {p.pid}: {obs_exe}")

        return {
            "status": "success",
            "message": "Đã tự động cấu hình 9:16, kết nối WebSocket và KHỞI ĐỘNG OBS Studio thành công!",
            "obs_path": obs_exe,
            "websocket_configured": ws_ok,
            "scene_configured": scene_ok,
            "obs_running": True,
        }
    except Exception as e:
        logger.error(f"Error launching OBS Studio: {e}")
        return {
            "status": "error",
            "message": f"Cấu hình thành công nhưng lỗi khi mở OBS: {e}",
            "websocket_configured": ws_ok,
            "scene_configured": scene_ok,
            "obs_running": False,
        }


if __name__ == "__main__":
    res = setup_and_launch_obs()
    print("RESULT:", json.dumps(res, indent=2, ensure_ascii=True))
