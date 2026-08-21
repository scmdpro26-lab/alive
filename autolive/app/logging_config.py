"""
SCMD Auto Live - Master System Logging Configuration.
Automatically records detailed runtime diagnostics from startup to shutdown.
Supports Rotating File Logs (UTF-8) and Console output with lifecycle markers.
"""

import atexit
from datetime import datetime
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import platform
import signal
import sys
import time
from typing import Optional

_START_TIME: float = time.time()
_LOG_INITIALIZED: bool = False
_SHUTDOWN_LOGGED: bool = False
_SESSION_LOG_PATH: Optional[Path] = None
_LATEST_LOG_PATH: Optional[Path] = None
_REGISTERED_ATEXIT: bool = False


class Utf8RotatingFileHandler(RotatingFileHandler):
    """RotatingFileHandler with guaranteed UTF-8 encoding across Windows/Linux."""

    def __init__(self, filename, mode="a", maxBytes=10 * 1024 * 1024, backupCount=10, encoding="utf-8", delay=False):
        super().__init__(filename, mode=mode, maxBytes=maxBytes, backupCount=backupCount, encoding=encoding, delay=delay)


def setup_system_logging(
    log_dir: Optional[str] = None,
    console_level: int = logging.INFO,
    file_level: int = logging.DEBUG,
    app_version: str = "4.6.0",
) -> Path:
    """
    Initializes root logging with dual handlers:
    1. Console StreamHandler (console_level, e.g. INFO)
    2. Rotating File Handler (file_level, e.g. DEBUG) inside log_dir with full traceback

    Registers atexit and signal hooks for clean shutdown logging.
    Returns the path to the active session log file.
    """
    global _LOG_INITIALIZED, _SESSION_LOG_PATH, _LATEST_LOG_PATH, _START_TIME, _SHUTDOWN_LOGGED, _REGISTERED_ATEXIT

    if _LOG_INITIALIZED and _SESSION_LOG_PATH and _SESSION_LOG_PATH.exists():
        return _SESSION_LOG_PATH

    _START_TIME = time.time()
    _SHUTDOWN_LOGGED = False

    # Determine log directory
    if not log_dir:
        base_dir = Path(__file__).resolve().parent.parent.parent
        log_path = base_dir / "logs"
    else:
        log_path = Path(log_dir)

    log_path.mkdir(parents=True, exist_ok=True)

    # Generate session-specific and latest log filenames
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_file = log_path / f"autolive_{timestamp_str}.log"
    latest_file = log_path / "autolive_latest.log"

    _SESSION_LOG_PATH = session_file
    _LATEST_LOG_PATH = latest_file

    # Root Logger setup
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Clean existing handlers to avoid duplicate log lines
    for h in list(root_logger.handlers):
        try:
            h.flush()
            h.close()
        except Exception:
            pass
        root_logger.removeHandler(h)

    # Detailed Format for File Logging
    file_formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] [%(process)d:%(threadName)s] %(name)s (%(filename)s:%(lineno)d): %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Compact Format for Console Output
    console_formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    # 1. Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(console_level)
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    # 2. Session File Handler (10MB max, 10 backups, UTF-8)
    file_handler = Utf8RotatingFileHandler(
        filename=str(session_file),
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding="utf-8",
    )
    file_handler.setLevel(file_level)
    file_handler.setFormatter(file_formatter)
    root_logger.addHandler(file_handler)

    # 3. Latest File Handler (Mirror to autolive_latest.log for easy tailing)
    try:
        latest_handler = Utf8RotatingFileHandler(
            filename=str(latest_file),
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8",
        )
        latest_handler.setLevel(file_level)
        latest_handler.setFormatter(file_formatter)
        root_logger.addHandler(latest_handler)
    except Exception:
        pass

    # Suppress overly chatty external third-party loggers if needed
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.INFO)

    _LOG_INITIALIZED = True

    # Log System Startup Banner
    logger = logging.getLogger("autolive.system")
    start_dt = datetime.fromtimestamp(_START_TIME).strftime("%Y-%m-%d %H:%M:%S")
    logger.info("=" * 80)
    logger.info(f"=== SCMD AUTO LIVE PRO v{app_version} SYSTEM STARTUP ===")
    logger.info(f"=== Startup Time: {start_dt} | PID: {os.getpid()} ===")
    logger.info(f"=== OS: {platform.system()} {platform.release()} ({platform.machine()}) | Python: {platform.python_version()} ===")
    logger.info(f"=== Primary Log File: {session_file} ===")
    logger.info(f"=== Latest Log Alias: {latest_file} ===")
    logger.info("=" * 80)

    # Register Shutdown Handlers once
    if not _REGISTERED_ATEXIT:
        def _shutdown_hook(reason: str = "NORMAL_EXIT"):
            _log_shutdown(reason)

        atexit.register(_shutdown_hook, "PROCESS_TERMINATION_ATEXIT")
        _REGISTERED_ATEXIT = True

        try:
            def _sig_handler(sig, frame):
                sig_name = signal.Signals(sig).name if hasattr(signal, "Signals") else f"SIG_{sig}"
                _log_shutdown(f"SIGNAL_INTERRUPT_{sig_name}")
                sys.exit(0)

            signal.signal(signal.SIGINT, _sig_handler)
            if hasattr(signal, "SIGTERM"):
                signal.signal(signal.SIGTERM, _sig_handler)
        except Exception:
            pass

    return session_file


def _log_shutdown(reason: str = "NORMAL_EXIT") -> None:
    """Logs the clean shutdown lifecycle marker and flushes all log handlers."""
    global _START_TIME, _SHUTDOWN_LOGGED
    if _SHUTDOWN_LOGGED:
        return
    _SHUTDOWN_LOGGED = True

    try:
        end_time = time.time()
        uptime_s = max(0.0, end_time - _START_TIME)
        uptime_formatted = f"{int(uptime_s // 3600):02d}h:{int((uptime_s % 3600) // 60):02d}m:{int(uptime_s % 60):02d}s"

        lines = [
            "=" * 80,
            "=== SCMD AUTO LIVE PRO SYSTEM SHUTDOWN ===",
            f"=== Reason: {reason} | Shutdown Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===",
            f"=== Total Session Uptime: {uptime_formatted} ({uptime_s:.2f} seconds) ===",
            "=" * 80,
        ]

        logger = logging.getLogger("autolive.system")
        for line in lines:
            record = logger.makeRecord("autolive.system", logging.INFO, "logging_config.py", 190, line, (), None)
            for h in list(logging.getLogger().handlers):
                try:
                    if hasattr(h, "stream") and getattr(h.stream, "closed", False):
                        continue
                    h.handle(record)
                except Exception:
                    pass
    except Exception:
        pass

    # Flush and safely close handlers
    for h in list(logging.getLogger().handlers):
        try:
            h.flush()
        except Exception:
            pass


def reset_logging_for_testing() -> None:
    """Helper for testing to reset logging state."""
    global _LOG_INITIALIZED, _SHUTDOWN_LOGGED, _SESSION_LOG_PATH, _LATEST_LOG_PATH
    for h in list(logging.getLogger().handlers):
        try:
            h.flush()
            h.close()
        except Exception:
            pass
        logging.getLogger().removeHandler(h)
    _LOG_INITIALIZED = False
    _SHUTDOWN_LOGGED = False
    _SESSION_LOG_PATH = None
    _LATEST_LOG_PATH = None


def get_session_log_path() -> Optional[Path]:
    """Returns the current session log file path."""
    return _SESSION_LOG_PATH


def get_latest_log_path() -> Optional[Path]:
    """Returns the latest alias log file path."""
    return _LATEST_LOG_PATH


def read_latest_logs(max_lines: int = 100) -> str:
    """Reads the last N lines from the active log file for runtime diagnostics."""
    target_path = _LATEST_LOG_PATH or _SESSION_LOG_PATH
    if not target_path or not target_path.exists():
        return "No log file found."
    try:
        with open(target_path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
            return "".join(lines[-max_lines:])
    except Exception as e:
        return f"Error reading log file: {e}"
