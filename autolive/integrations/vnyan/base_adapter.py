"""
VNyan / 3D Avatar Adapter Abstract Interface.
Decouples visual performer engines (VNyan, VTube Studio, Warudo) from the core system (Invariant 6).
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class VNyanAdapterInterface(ABC):
    """
    Abstract interface for VNyan/Avatar WebSocket integration.
    """

    @property
    @abstractmethod
    def is_connected(self) -> bool:
        pass

    @abstractmethod
    async def connect(self, host: str = "localhost", port: int = 8000, key: str = "") -> bool:
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        pass

    @abstractmethod
    async def trigger_action(self, action_name: str, parameters: Optional[Dict[str, Any]] = None) -> bool:
        """Trigger an animation node or gesture (e.g. POINT_RIGHT, CELEBRATE, GREETING)."""
        pass

    @abstractmethod
    async def set_expression(self, expression_name: str, duration_s: float = 0.0) -> bool:
        """Trigger facial expression (e.g. HAPPY, SURPRISED, THINKING)."""
        pass

    @abstractmethod
    async def set_hotkey(self, hotkey_name: str) -> bool:
        """Trigger a registered VNyan hotkey."""
        pass
