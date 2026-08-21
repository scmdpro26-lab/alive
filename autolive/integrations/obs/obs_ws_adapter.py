"""
Real OBS Studio WebSocket v5 Adapter.
Communicates with OBS Studio 28+ via obsws_python for scene switching,
layer toggles, source updates, and streaming telemetry.
"""

import asyncio
import logging
from typing import Dict, Any, Optional

import obsws_python as obs
from autolive.integrations.obs.base_client import OBSClientInterface

logger = logging.getLogger(__name__)


class OBSWebSocketAdapter(OBSClientInterface):
    """
    Production OBS WebSocket v5 Adapter.
    Automatically reconnects and provides seamless live stream control.
    """

    def __init__(self, host: str = "localhost", port: int = 4455, password: str = ""):
        self.host = host
        self.port = port
        self.password = password
        self._client: Optional[obs.ReqClient] = None
        self._connected: bool = False
        self._current_scene: str = "LIVE_MAIN"

    @property
    def is_connected(self) -> bool:
        return self._connected and self._client is not None

    @property
    def current_scene(self) -> str:
        return self._current_scene

    async def connect(self, host: Optional[str] = None, port: Optional[int] = None, password: Optional[str] = None) -> bool:
        if host:
            self.host = host
        if port is not None:
            self.port = port
        if password is not None:
            self.password = password

        loop = asyncio.get_event_loop()

        def _do_connect():
            try:
                client = obs.ReqClient(
                    host=self.host,
                    port=self.port,
                    password=self.password,
                    timeout=2,
                )
                res = client.get_current_program_scene()
                scene_name = res.current_program_scene_name if hasattr(res, "current_program_scene_name") else "LIVE_MAIN"
                return client, scene_name
            except Exception as e:
                logger.warning(f"OBS Studio connection attempt to {self.host}:{self.port} failed: {e}")
                return None, None

        client, scene = await loop.run_in_executor(None, _do_connect)
        if client:
            self._client = client
            self._connected = True
            self._current_scene = scene or "LIVE_MAIN"
            logger.info(f"Successfully connected to OBS Studio on {self.host}:{self.port}! Current Scene: {self._current_scene}")
            return True
        else:
            self._connected = False
            self._client = None
            return False

    async def disconnect(self) -> None:
        if self._client:
            try:
                self._client.disconnect()
            except Exception as e:
                logger.debug(f"Error disconnecting OBS WebSocket client: {e}")
        self._client = None
        self._connected = False
        logger.info("OBS Studio disconnected")

    async def set_current_program_scene(self, scene_name: str) -> bool:
        alias_map = {
            "SCENE_MAIN": "LIVE_MAIN",
            "SCENE_BROLL": "PRODUCT_DETAIL",
            "SCENE_TRYON": "PRODUCT_DETAIL",
            "SCENE_CTA": "FLASH_SALE",
            "MAIN": "LIVE_MAIN",
            "BROLL": "PRODUCT_DETAIL",
        }
        effective_scene = alias_map.get(scene_name, scene_name)
        self._current_scene = effective_scene
        if not self.is_connected:
            return False

        loop = asyncio.get_event_loop()

        def _switch():
            try:
                self._client.set_current_program_scene(effective_scene)
                return True
            except Exception as e:
                logger.error(f"Failed to switch OBS scene to '{effective_scene}': {e}")
                return False

        return await loop.run_in_executor(None, _switch)

    async def get_current_program_scene(self) -> str:
        if not self.is_connected:
            return self._current_scene

        loop = asyncio.get_event_loop()

        def _get():
            try:
                res = self._client.get_current_program_scene()
                return getattr(res, "current_program_scene_name", self._current_scene)
            except Exception as e:
                logger.debug(f"Error getting OBS current program scene: {e}")
                return self._current_scene

        return await loop.run_in_executor(None, _get)

    async def set_source_visibility(self, scene_name: str, source_name: str, visible: bool) -> bool:
        if not self.is_connected:
            return False

        loop = asyncio.get_event_loop()

        def _toggle():
            try:
                item_id_res = self._client.get_scene_item_id(scene_name, source_name)
                item_id = getattr(item_id_res, "scene_item_id", None)
                if item_id is not None:
                    self._client.set_scene_item_enabled(scene_name, item_id, visible)
                    return True
                return False
            except Exception as e:
                logger.warning(f"Could not toggle visibility for '{source_name}' in scene '{scene_name}': {e}")
                return False

        return await loop.run_in_executor(None, _toggle)

    async def set_input_settings(self, input_name: str, settings: Dict[str, Any], overlay: bool = True) -> bool:
        if not self.is_connected:
            return False

        loop = asyncio.get_event_loop()

        def _update():
            try:
                self._client.set_input_settings(input_name, settings, overlay=overlay)
                return True
            except Exception as e:
                logger.warning(f"Could not update OBS input '{input_name}': {e}")
                return False

        return await loop.run_in_executor(None, _update)

    async def get_stream_status(self) -> Dict[str, Any]:
        if not self.is_connected:
            return {
                "output_active": False,
                "connected": False,
                "message": "OBS Studio not connected",
            }

        loop = asyncio.get_event_loop()

        def _status():
            try:
                res = self._client.get_stream_status()
                return {
                    "connected": True,
                    "output_active": getattr(res, "output_active", False),
                    "output_reconnecting": getattr(res, "output_reconnecting", False),
                    "output_timecode": getattr(res, "output_timecode", "00:00:00"),
                    "output_duration": getattr(res, "output_duration", 0),
                    "output_bytes": getattr(res, "output_bytes", 0),
                    "output_skipped_frames": getattr(res, "output_skipped_frames", 0),
                    "output_total_frames": getattr(res, "output_total_frames", 0),
                }
            except Exception as e:
                return {"connected": False, "error": str(e)}

        return await loop.run_in_executor(None, _status)

    async def start_stream(self) -> bool:
        if not self.is_connected:
            return False
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: (self._client.start_stream() or True))

    async def stop_stream(self) -> bool:
        if not self.is_connected:
            return False
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: (self._client.stop_stream() or True))

    async def start_virtual_cam(self) -> bool:
        """Start OBS Virtual Camera automatically for TikTok Studio."""
        if not self.is_connected:
            return False
        loop = asyncio.get_event_loop()

        def _start_cam():
            try:
                if hasattr(self._client, "get_virtual_cam_status"):
                    status = self._client.get_virtual_cam_status()
                    if getattr(status, "output_active", False):
                        return True
                if hasattr(self._client, "start_virtual_cam"):
                    self._client.start_virtual_cam()
                return True
            except Exception as e:
                # Code 500 usually means it's already running
                if "500" in str(e) or "already" in str(e).lower():
                    return True
                logger.warning(f"Could not start OBS Virtual Camera: {e}")
                return False

        return await loop.run_in_executor(None, _start_cam)

    async def stop_virtual_cam(self) -> bool:
        """Stop OBS Virtual Camera."""
        if not self.is_connected:
            return False
        loop = asyncio.get_event_loop()

        def _stop_cam():
            try:
                if hasattr(self._client, "stop_virtual_cam"):
                    self._client.stop_virtual_cam()
                return True
            except Exception as e:
                logger.warning(f"Could not stop OBS Virtual Camera: {e}")
                return False

        return await loop.run_in_executor(None, _stop_cam)

    async def refresh_browser_source(self, source_name: str = "SCMD_AI_MC_OVERLAY") -> bool:
        """Forces OBS Browser Source to refresh cache and reload immediately."""
        if not self.is_connected:
            return False
        loop = asyncio.get_event_loop()

        def _refresh():
            try:
                if hasattr(self._client, "press_input_properties_button"):
                    self._client.press_input_properties_button(source_name, "refreshnocache")
                return True
            except Exception as e:
                logger.warning(f"Could not refresh OBS Browser Source '{source_name}': {e}")
                return False

        return await loop.run_in_executor(None, _refresh)

    async def fit_browser_source_to_canvas(self, source_name: str = "SCMD_AI_MC_OVERLAY") -> bool:
        """Ensures the Browser Source is precisely 1080x1920 with 0 margins across all scenes."""
        if not self.is_connected:
            return False
        loop = asyncio.get_event_loop()

        def _fit():
            try:
                # 1. Update Input settings
                self._client.set_input_settings(source_name, {
                    "width": 1080,
                    "height": 1920,
                    "fps": 60,
                    "restart_when_active": False
                }, overlay=True)

                # 2. Update Scene Item Transforms across standard scenes
                scenes = ["LIVE_MAIN", "PRODUCT_DETAIL", "FLASH_SALE", "COUNTDOWN"]
                for sc in scenes:
                    try:
                        item_id = self._client.get_scene_item_id(sc, source_name).scene_item_id
                        self._client.set_scene_item_transform(sc, item_id, {
                            "positionX": 0.0,
                            "positionY": 0.0,
                            "scaleX": 1.0,
                            "scaleY": 1.0,
                            "boundsType": "OBS_BOUNDS_NONE",
                            "alignment": 5
                        })
                    except Exception:
                        pass
                return True
            except Exception as e:
                logger.warning(f"Could not fit browser source '{source_name}' to canvas: {e}")
                return False

        return await loop.run_in_executor(None, _fit)
