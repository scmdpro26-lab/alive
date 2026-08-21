"""
Application Configuration with Hardened Security Defaults.
"""

from dataclasses import dataclass, field
from typing import Optional
import os
import secrets


def _get_or_create_obs_password() -> str:
    """Retrieve or generate a persistent strong password for OBS WebSocket v5."""
    env_pwd = os.getenv("SCMD_OBS_PASSWORD")
    if env_pwd is not None:
        return env_pwd
    secret_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
    secret_file = os.path.join(secret_dir, ".obs_secret")
    try:
        if os.path.exists(secret_file):
            with open(secret_file, "r", encoding="utf-8") as f:
                saved = f.read().strip()
                if saved:
                    return saved
        new_pwd = secrets.token_hex(12)
        os.makedirs(secret_dir, exist_ok=True)
        with open(secret_file, "w", encoding="utf-8") as f:
            f.write(new_pwd)
        return new_pwd
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"Could not persist OBS secret file ({e}), using ephemeral secret.")
        return secrets.token_hex(12)


@dataclass
class AppConfig:
    app_name: str = "AI Auto Live Commerce Platform"
    version: str = "4.6.0"
    # [BẢO MẬT] Mặc định bind 127.0.0.1 (Loopback) để ngăn chặn truy cập trái phép từ mạng LAN/Wi-Fi.
    # Muốn mở rộng LAN có thể set biến môi trường SCMD_HOST=0.0.0.0
    host: str = os.getenv("SCMD_HOST", "127.0.0.1")
    port: int = int(os.getenv("SCMD_PORT", "8000"))
    debug: bool = os.getenv("SCMD_DEBUG", "false").lower() in ("true", "1")
    # API Key tuỳ chọn từ biến môi trường. Nếu để None, hệ thống sẽ tự sinh session token bảo mật.
    api_key: Optional[str] = os.getenv("SCMD_API_KEY", None)

    # [BẢO MẬT OBS] Cấu hình WebSocket v5 có mật khẩu xác thực bảo vệ cổng 4455
    obs_host: str = os.getenv("SCMD_OBS_HOST", "localhost")
    obs_port: int = int(os.getenv("SCMD_OBS_PORT", "4455"))
    obs_password: str = field(default_factory=_get_or_create_obs_password)

    # [BẢO MẬT WEBHOOK TIKTOK] Khóa bí mật dùng để xác thực chữ ký HMAC-SHA256
    # Khóa này bảo vệ endpoint POST /api/tiktok/webhook khỏi bị giả mạo payload đơn hàng / comment
    tiktok_webhook_secret: Optional[str] = os.getenv(
        "SCMD_TIKTOK_WEBHOOK_SECRET",
        os.getenv("TIKTOK_APP_SECRET", None)
    )

    # [CHỐNG FAKE SOCIAL PROOF] Cờ cho phép chạy simulator test.
    # Mặc định cho phép khi chạy local standalone (SCMD_ALLOW_SIMULATIONS=true).
    allow_simulations: bool = os.getenv("SCMD_ALLOW_SIMULATIONS", "true").lower() in ("true", "1") or (
        os.getenv("SCMD_DEBUG", "false").lower() in ("true", "1")
    )

    ui_dir: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ui")
