"""
Mock OBS Adapter for offline testing and verification.
"""

from typing import Dict, Any
import logging

from autolive.integrations.obs.base_client import OBSClientInterface

logger = logging.getLogger(__name__)


class MockOBSAdapter(OBSClientInterface):
    """
    In-memory OBS adapter simulating scene switches, source visibility, and text updates.
    """

    def __init__(self):
        self._connected: bool = False
        self.current_scene: str = "LIVE_MAIN"
        self.source_visibility: Dict[str, bool] = {}  # "scene:source" -> visible
        self.input_settings: Dict[str, Dict[str, Any]] = {}  # input_name -> settings dict
        self.switch_history: list = []

    @property
    def is_connected(self) -> bool:
        return self._connected

    async def connect(self, host: str = "localhost", port: int = 4455, password: str = "") -> bool:
        self._connected = True
        logger.info(f"MockOBSAdapter connected to {host}:{port}")
        return True

    async def disconnect(self) -> None:
        self._connected = False
        logger.info("MockOBSAdapter disconnected")

    async def set_current_program_scene(self, scene_name: str) -> bool:
        self.current_scene = scene_name
        self.switch_history.append(scene_name)
        logger.debug(f"MockOBS switched scene to: {scene_name}")
        return True

    async def get_current_program_scene(self) -> str:
        return self.current_scene

    async def set_source_visibility(self, scene_name: str, source_name: str, visible: bool) -> bool:
        key = f"{scene_name}:{source_name}"
        self.source_visibility[key] = visible
        logger.debug(f"MockOBS set visibility: {key} = {visible}")
        return True

    async def set_input_settings(self, input_name: str, settings: Dict[str, Any], overlay: bool = True) -> bool:
        if input_name not in self.input_settings:
            self.input_settings[input_name] = {}
        self.input_settings[input_name].update(settings)
        logger.debug(f"MockOBS updated input {input_name}: {settings}")
        return True

    async def get_stream_status(self) -> Dict[str, Any]:
        return {
            "output_active": True,
            "output_reconnecting": False,
            "output_timecode": "01:23:45",
            "output_duration": 5025,
            "output_bytes": 1024000,
            "output_skipped_frames": 0,
            "output_total_frames": 150000,
        }
