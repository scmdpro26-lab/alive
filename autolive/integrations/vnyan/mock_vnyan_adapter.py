"""
Mock VNyan Adapter for offline testing and visual animation simulation.
"""

from typing import Dict, Any, List, Optional
import logging

from autolive.integrations.vnyan.base_adapter import VNyanAdapterInterface

logger = logging.getLogger(__name__)


class MockVNyanAdapter(VNyanAdapterInterface):
    """
    Simulates VNyan animation triggers and expression tracking in-memory.
    """

    def __init__(self):
        self._connected: bool = False
        self.triggered_actions: List[str] = []
        self.current_expression: Optional[str] = None
        self.triggered_hotkeys: List[str] = []

    @property
    def is_connected(self) -> bool:
        return self._connected

    async def connect(self, host: str = "localhost", port: int = 8000, key: str = "") -> bool:
        self._connected = True
        logger.info(f"MockVNyanAdapter connected to {host}:{port}")
        return True

    async def disconnect(self) -> None:
        self._connected = False
        logger.info("MockVNyanAdapter disconnected")

    async def trigger_action(self, action_name: str, parameters: Optional[Dict[str, Any]] = None) -> bool:
        self.triggered_actions.append(action_name)
        logger.debug(f"MockVNyan triggered action: {action_name} with params={parameters}")
        return True

    async def set_expression(self, expression_name: str, duration_s: float = 0.0) -> bool:
        self.current_expression = expression_name
        logger.debug(f"MockVNyan set expression: {expression_name}")
        return True

    async def set_hotkey(self, hotkey_name: str) -> bool:
        self.triggered_hotkeys.append(hotkey_name)
        logger.debug(f"MockVNyan triggered hotkey: {hotkey_name}")
        return True
