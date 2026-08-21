"""
OBS Client Abstract Interface.
Decouples OBS WebSocket communication from the core system (Invariant 5).
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class OBSClientInterface(ABC):
    """
    Abstract interface for OBS WebSocket clients.
    """

    @property
    @abstractmethod
    def is_connected(self) -> bool:
        pass

    @abstractmethod
    async def connect(self, host: str = "localhost", port: int = 4455, password: str = "") -> bool:
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        pass

    @abstractmethod
    async def set_current_program_scene(self, scene_name: str) -> bool:
        pass

    @abstractmethod
    async def get_current_program_scene(self) -> str:
        pass

    @abstractmethod
    async def set_source_visibility(self, scene_name: str, source_name: str, visible: bool) -> bool:
        pass

    @abstractmethod
    async def set_input_settings(self, input_name: str, settings: Dict[str, Any], overlay: bool = True) -> bool:
        """Update text source or media source settings (e.g. LED text, price, timer)."""
        pass

    @abstractmethod
    async def get_stream_status(self) -> Dict[str, Any]:
        """Returns streaming state, fps, dropped frames, output time."""
        pass

    async def start_stream(self) -> bool:
        return False

    async def stop_stream(self) -> bool:
        return False

    async def start_virtual_cam(self) -> bool:
        """Start OBS Virtual Camera automatically."""
        return False

    async def stop_virtual_cam(self) -> bool:
        """Stop OBS Virtual Camera."""
        return False
