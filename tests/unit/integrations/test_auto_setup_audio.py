"""
Unit tests for VB-Cable Virtual Audio Auto Setup & Verification
"""

import pytest
from unittest.mock import patch, MagicMock

from autolive.integrations.audio.auto_setup_audio import (
    is_admin,
    check_vbcable_installed,
    run_silent_installer,
    verify_and_setup_audio_flow,
)


class TestAutoSetupAudio:

    def test_is_admin_safe(self):
        result = is_admin()
        assert isinstance(result, bool)

    def test_check_vbcable_installed_detected(self):
        mock_devices = [
            {"name": "Realtek High Definition Audio", "max_input_channels": 2},
            {"name": "CABLE Input (VB-Audio Virtual Cable)", "max_input_channels": 2},
        ]
        with patch("sounddevice.query_devices", return_value=mock_devices):
            assert check_vbcable_installed() is True

    def test_check_vbcable_installed_not_found(self):
        mock_devices = [
            {"name": "Speakers (Realtek Audio)", "max_input_channels": 0},
            {"name": "Microphone (Realtek Audio)", "max_input_channels": 2},
        ]
        with patch("sounddevice.query_devices", return_value=mock_devices):
            assert check_vbcable_installed() is False

    def test_check_vbcable_handles_exception_gracefully(self):
        with patch("sounddevice.query_devices", side_effect=RuntimeError("Audio subsystem error")):
            assert check_vbcable_installed() is False

    def test_run_silent_installer_non_admin(self):
        with patch("autolive.integrations.audio.auto_setup_audio.is_admin", return_value=False):
            assert run_silent_installer() is False

    def test_run_silent_installer_missing_file(self):
        with patch("autolive.integrations.audio.auto_setup_audio.is_admin", return_value=True):
            with patch("os.path.exists", return_value=False):
                assert run_silent_installer() is False

    def test_run_silent_installer_success(self):
        with patch("autolive.integrations.audio.auto_setup_audio.is_admin", return_value=True):
            with patch("os.path.exists", return_value=True):
                with patch("ctypes.windll.shell32.ShellExecuteW", return_value=42):
                    assert run_silent_installer() is True

    @pytest.mark.asyncio
    async def test_verify_and_setup_audio_flow_ready(self):
        with patch("autolive.integrations.audio.auto_setup_audio.check_vbcable_installed", return_value=True):
            res = await verify_and_setup_audio_flow()
            assert res["status"] == "ready"
            assert "thành công" in res["message"]

    @pytest.mark.asyncio
    async def test_verify_and_setup_audio_flow_pending_reboot(self):
        with patch("autolive.integrations.audio.auto_setup_audio.check_vbcable_installed", return_value=False):
            with patch("autolive.integrations.audio.auto_setup_audio.run_silent_installer", return_value=True):
                res = await verify_and_setup_audio_flow()
                assert res["status"] == "pending_reboot"
                assert "khởi động lại" in res["message"]

    @pytest.mark.asyncio
    async def test_verify_and_setup_audio_flow_error(self):
        with patch("autolive.integrations.audio.auto_setup_audio.check_vbcable_installed", return_value=False):
            with patch("autolive.integrations.audio.auto_setup_audio.run_silent_installer", return_value=False):
                res = await verify_and_setup_audio_flow()
                assert res["status"] == "error"
                assert "thất bại" in res["message"]
