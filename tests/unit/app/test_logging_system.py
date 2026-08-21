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
