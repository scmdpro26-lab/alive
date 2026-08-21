"""
Automatic OBS Studio Setup & 1-Click Zero-Friction Launcher.
Auto-configures OBS WebSocket v5 and injects pre-configured 9:16 Live Scenes.
"""

import json
import logging
import os
import subprocess
import uuid
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


def get_obs_appdata_dir() -> Path:
    appdata = os.environ.get("APPDATA", "")
    return Path(appdata) / "obs-studio"


def find_obs_executable() -> Optional[str]:
    """Find OBS Studio executable on the system."""
    import winreg
    # 1. Try Windows Registry
    for hkey in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(hkey, r"SOFTWARE\OBS Studio") as key:
                install_dir, _ = winreg.QueryValueEx(key, "")
                candidate = os.path.join(install_dir, "bin", "64bit", "obs64.exe")
                if os.path.isfile(candidate):
                    return candidate
        except Exception:
            pass

    # 2. Try common installation directories across drives
    candidates = [
        r"C:\Program Files\obs-studio\bin\64bit\obs64.exe",
        r"C:\Program Files (x86)\obs-studio\bin\64bit\obs64.exe",
        r"D:\obs-studio\bin\64bit\obs64.exe",
        r"D:\Program Files\obs-studio\bin\64bit\obs64.exe",
        r"E:\obs-studio\bin\64bit\obs64.exe",
        r"E:\Program Files\obs-studio\bin\64bit\obs64.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\obs-studio\bin\64bit\obs64.exe"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c

    # 3. Check common desktop shortcuts (User Desktop & Public Desktop)
    desktop_shortcuts = [
        os.path.expanduser(r"~\Desktop\OBS Studio.lnk"),
        r"C:\Users\Public\Desktop\OBS Studio.lnk",
    ]
    for desktop_lnk in desktop_shortcuts:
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


def terminate_stale_obs_processes() -> None:
    """Terminates any stale/zombie obs64.exe or obs-browser-page.exe processes to avoid CEF lock errors (Exit code 21)."""
    try:
        subprocess.run(
            ["taskkill", "/F", "/IM", "obs64.exe", "/IM", "obs-browser-page.exe", "/T"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            shell=False
        )
        import time
        time.sleep(0.8)
    except Exception as e:
        logger.warning(f"Could not kill stale OBS processes: {e}")


def clear_obs_crash_locks():
    """Clear .sentinel crash detection files and stale CEF browser locks to avoid Exit code 21."""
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

    # Clear stale CEF lockfiles
    browser_dir = obs_dir / "plugin_config" / "obs-browser"
    if browser_dir.is_dir():
        for lock_name in ("LOCK", "lockfile", "SingletonLock", "SingletonCookie", "SingletonSocket"):
            lf = browser_dir / lock_name
            try:
                if lf.exists():
                    lf.unlink(missing_ok=True)
            except Exception:
                pass


def auto_configure_obs_websocket(password: Optional[str] = None) -> bool:
    """Enables OBS WebSocket Server on port 4455 with secure password authentication."""
    if password is None:
        try:
            from autolive.app.config import AppConfig
            password = AppConfig().obs_password
        except Exception:
            password = ""

    obs_dir = get_obs_appdata_dir()
    ws_dir = obs_dir / "plugin_config" / "obs-websocket"
    ws_dir.mkdir(parents=True, exist_ok=True)
    config_file = ws_dir / "config.json"

    auth_required = bool(password)
    cfg = {
        "alerts_enabled": False,
        "auth_required": auth_required,
        "first_load": False,
        "server_enabled": True,
        "server_password": password or "",
        "server_port": 4455,
    }

    try:
        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
        logger.info(f"Auto-configured OBS WebSocket on port 4455 (auth_required={auth_required}) in {config_file}")
        return True
    except Exception as e:
        logger.error(f"Failed to write OBS WebSocket config: {e}")
        return False



def _ensure_global_ini_active(obs_dir: Path) -> None:
    """Ensure global.ini points to SCMD_Auto_Live and SCMD_Profile."""
    global_ini = obs_dir / "global.ini"
    if global_ini.is_file():
        try:
            content = global_ini.read_text(encoding="utf-8-sig", errors="ignore")
            lines = content.splitlines()
            new_lines = []
            has_sc = False
            has_pf = False
            for line in lines:
                if line.startswith("SceneCollection=") or line.startswith("SceneCollectionFile="):
                    if not has_sc:
                        new_lines.append("SceneCollection=SCMD_Auto_Live")
                        new_lines.append("SceneCollectionFile=SCMD_Auto_Live")
                        has_sc = True
                elif line.startswith("Profile=") or line.startswith("ProfileDir="):
                    if not has_pf:
                        new_lines.append("Profile=SCMD_Profile")
                        new_lines.append("ProfileDir=SCMD_Profile")
                        has_pf = True
                else:
                    new_lines.append(line)
            if not has_sc:
                new_lines.append("SceneCollection=SCMD_Auto_Live")
                new_lines.append("SceneCollectionFile=SCMD_Auto_Live")
            if not has_pf:
                new_lines.append("Profile=SCMD_Profile")
                new_lines.append("ProfileDir=SCMD_Profile")
            global_ini.write_text("\n".join(new_lines), encoding="utf-8")
        except Exception as ge:
            logger.warning(f"Could not update global.ini: {ge}")


def generate_scmd_scene_collection(
    auth_token: Optional[str] = None,
    force_overwrite: bool = False
) -> bool:
    """Creates/preserves a ready-to-broadcast 9:16 vertical Scene Collection in OBS Studio with auto-fit bounds."""
    obs_dir = get_obs_appdata_dir()
    scenes_dir = obs_dir / "basic" / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    scene_file = scenes_dir / "SCMD_Auto_Live.json"

    overlay_url = "http://localhost:8000/mc-overlay.html?v=9.0"
    if auth_token:
        overlay_url = f"http://localhost:8000/mc-overlay.html?token={auth_token}&v=9.0"

    # 1. Non-destructive check: If scene file exists and force_overwrite is False, preserve user customizations
    if scene_file.is_file() and not force_overwrite:
        try:
            with open(scene_file, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
            if isinstance(existing_data, dict) and "sources" in existing_data:
                updated = False
                # Ensure security token is updated in browser source if present
                for src in existing_data.get("sources", []):
                    if src.get("name") == "SCMD_AI_MC_OVERLAY" and src.get("id") == "browser_source":
                        settings = src.get("settings", {})
                        if auth_token:
                            current_url = settings.get("url", "")
                            if "token=" not in current_url or f"token={auth_token}" not in current_url:
                                settings["url"] = overlay_url
                                updated = True

                # Upgrade existing scene items to 9:16 auto-fit bounds (bounds_type=2: OBS_BOUNDS_SCALE_INNER)
                for src in existing_data.get("sources", []):
                    if src.get("id") == "scene":
                        settings = src.get("settings", {})
                        for item in settings.get("items", []):
                            if item.get("name") == "SCMD_AI_MC_OVERLAY":
                                if item.get("bounds_type") != 2 or not item.get("bounds"):
                                    item["bounds_type"] = 2
                                    item["bounds"] = {"x": 1080.0, "y": 1920.0}
                                    item["bounds_align"] = 5
                                    item["align"] = 5
                                    item["pos"] = {"x": 0.0, "y": 0.0}
                                    item["scale"] = {"x": 1.0, "y": 1.0}
                                    updated = True

                if updated:
                    with open(scene_file, "w", encoding="utf-8") as f:
                        json.dump(existing_data, f, indent=2, ensure_ascii=False)
                    logger.info("Updated existing SCMD_Auto_Live Scene Collection with 9:16 auto-fit bounds & token.")
                else:
                    logger.info("Preserved existing SCMD_Auto_Live Scene Collection without destructive overwrite.")

                _ensure_global_ini_active(obs_dir)
                return True
        except Exception as e:
            logger.warning(f"Existing SCMD_Auto_Live.json invalid ({e}), regenerating clean 9:16 scene collection...")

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
                    "url": overlay_url,
                    "width": 1080,
                    "height": 1920,
                    "fps": 60,
                    "reroute_audio": False,
                    "restart_when_active": False,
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
                            "align": 5,
                            "bounds": {"x": 1080.0, "y": 1920.0},
                            "bounds_type": 2,
                            "bounds_align": 5,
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
                            "align": 5,
                            "bounds": {"x": 1080.0, "y": 1920.0},
                            "bounds_type": 2,
                            "bounds_align": 5,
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
                            "align": 5,
                            "bounds": {"x": 1080.0, "y": 1920.0},
                            "bounds_type": 2,
                            "bounds_align": 5,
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
                            "align": 5,
                            "bounds": {"x": 1080.0, "y": 1920.0},
                            "bounds_type": 2,
                            "bounds_align": 5,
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
        logger.info(f"Generated SCMD_Auto_Live 9:16 Scene Collection with Auto-Fit Bounds in {scene_file}")

        _ensure_global_ini_active(obs_dir)
        return True
    except Exception as e:
        logger.error(f"Failed to generate SCMD scene collection: {e}")
        return False


def auto_configure_obs_profile() -> bool:
    """Creates/updates a 9:16 vertical (1080x1920 @ 60 FPS) OBS profile."""
    try:
        obs_dir = get_obs_appdata_dir()
        profile_dirs = [
            obs_dir / "basic" / "profiles" / "SCMD_Profile",
            obs_dir / "basic" / "profiles" / "Untitled",
        ]

        profile_content = (
            "[General]\n"
            "Name=SCMD_Profile\n\n"
            "[Video]\n"
            "BaseCX=1080\n"
            "BaseCY=1920\n"
            "OutputCX=1080\n"
            "OutputCY=1920\n"
            "FPSCommon=60\n"
            "FPSInt=60\n"
            "FPSNum=60\n"
            "FPSDen=1\n"
            "ScaleType=bicubic\n\n"
            "[Output]\n"
            "Mode=Simple\n\n"
            "[SimpleOutput]\n"
            "VBitrate=6000\n"
            "ABitrate=160\n"
        )

        for p_dir in profile_dirs:
            p_dir.mkdir(parents=True, exist_ok=True)
            ini_file = p_dir / "basic.ini"
            ini_file.write_text(profile_content, encoding="utf-8")

        logger.info("Auto-configured OBS 9:16 60FPS profile in SCMD_Profile and Untitled.")
        return True
    except Exception as e:
        logger.warning(f"Could not auto-configure OBS profile: {e}")
        return False


def is_obs_process_running() -> bool:
    """Checks if an obs64.exe process is currently active on the host."""
    try:
        res = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq obs64.exe"],
            capture_output=True,
            text=True,
            timeout=3.0,
            shell=False
        )
        return "obs64.exe" in (res.stdout or "")
    except Exception:
        return False


def setup_and_launch_obs(
    obs_password: Optional[str] = None,
    auth_token: Optional[str] = None,
    force_reset: bool = False
) -> Dict[str, Any]:
    """1-Click Complete Auto Setup and Launch for OBS Studio with Password Protection & Non-Destructive Config."""
    # Check if OBS is already running
    obs_already_running = is_obs_process_running()

    if not obs_already_running:
        # 0. Kill any zombie OBS/CEF processes holding file locks
        terminate_stale_obs_processes()

        # 1. Clear crash lock sentinel files and CEF lockfiles
        clear_obs_crash_locks()

    # 2. Auto-configure WebSocket with password protection
    ws_ok = auto_configure_obs_websocket(password=obs_password)

    # 3. Auto-configure 9:16 60FPS Video Profile
    profile_ok = auto_configure_obs_profile()

    # 4. Auto-generate/Preserve 9:16 Scene Collection
    scene_ok = generate_scmd_scene_collection(auth_token=auth_token, force_overwrite=force_reset)

    # 5. Find OBS Executable
    obs_exe = find_obs_executable()
    if not obs_exe and not obs_already_running:
        return {
            "status": "warning",
            "message": "Đã tự động cấu hình xong Scene 9:16, Profile 60FPS và WebSocket cho OBS! Vui lòng mở OBS Studio từ màn hình Desktop.",
            "websocket_configured": ws_ok,
            "scene_configured": scene_ok,
            "profile_configured": profile_ok,
            "obs_running": False,
        }

    if obs_already_running:
        logger.info("OBS Studio is already running. Skipping duplicate launch to prevent port 4455 collision.")
        return {
            "status": "success",
            "message": "OBS Studio đang hoạt động. Đã cấu hình và kết nối WebSocket v5 (cổng 4455) thành công!",
            "obs_path": obs_exe or "obs64.exe",
            "websocket_configured": ws_ok,
            "scene_configured": scene_ok,
            "profile_configured": profile_ok,
            "obs_running": True,
        }

    # 6. Launch OBS in Foreground Interactive Session with 9:16 Collection & Virtual Cam
    try:
        obs_dir = os.path.dirname(obs_exe)
        p = subprocess.Popen(
            [
                obs_exe,
                "--profile", "SCMD_Profile",
                "--collection", "SCMD_Auto_Live",
                "--scene", "LIVE_MAIN",
                "--startvirtualcam",
                "--disable-missing-files-check",
            ],
            cwd=obs_dir,
            shell=False,
        )
        logger.info(f"Launched OBS Studio PID {p.pid}: {obs_exe}")

        return {
            "status": "success",
            "message": "Đã tự động cấu hình 9:16 60FPS, kết nối WebSocket và KHỞI ĐỘNG OBS Virtual Camera thành công!",
            "obs_path": obs_exe,
            "websocket_configured": ws_ok,
            "scene_configured": scene_ok,
            "profile_configured": profile_ok,
            "obs_running": True,
        }
    except Exception as e:
        logger.error(f"Error launching OBS Studio: {e}")
        return {
            "status": "error",
            "message": f"Cấu hình thành công nhưng lỗi khi mở OBS: {e}",
            "websocket_configured": ws_ok,
            "scene_configured": scene_ok,
            "profile_configured": profile_ok,
            "obs_running": False,
        }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="SCMD Auto Live OBS Auto Setup")
    parser.add_argument("--force", "--reset", dest="force_reset", action="store_true", help="Force recreate OBS scene collection")
    parser.add_argument("--token", dest="auth_token", type=str, default=None, help="Authentication token for overlay")
    parser.add_argument("--password", dest="obs_password", type=str, default=None, help="OBS WebSocket password")
    args = parser.parse_args()

    res = setup_and_launch_obs(
        obs_password=args.obs_password,
        auth_token=args.auth_token,
        force_reset=args.force_reset
    )
    print("RESULT:", json.dumps(res, indent=2, ensure_ascii=True))
