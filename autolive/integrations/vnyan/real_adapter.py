"""
Real VNyan / 3D Avatar WebSocket Adapter.
Communicates in real-time with VNyan / VTube Studio / Warudo via WebSocket protocol.
Supports triggers, facial expressions, hotkeys, and automated reconnects.
"""

import asyncio
import json
import logging
from typing import Dict, Any, Optional, List
import websockets

from autolive.integrations.vnyan.base_adapter import VNyanAdapterInterface

logger = logging.getLogger(__name__)


class RealVNyanAdapter(VNyanAdapterInterface):
    """
    Production-grade VNyan & 3D Avatar WebSocket Adapter.
    Features:
      1. Real-time WebSocket transmission of animation triggers and gestures to VNyan.
      2. Automated background reconnection when VNyan starts or restarts.
      3. Expression tracking and hotkey invocation.
      4. Fallback tracking for OBS Browser HTML5 Virtual MC Overlay.
    """

    def __init__(self, host: str = "localhost", port: int = 8001, api_key: str = ""):
        self.host = host
        self.port = port
        self.api_key = api_key
        self._ws: Optional[websockets.WebSocketClientProtocol] = None
        self._connected: bool = False
        self._reconnect_task: Optional[asyncio.Task] = None
        self.current_action: str = "IDLE"
        self.current_expression: str = "NEUTRAL"
        self.messages_sent: int = 0
        self.action_history: List[str] = []

    @property
    def is_connected(self) -> bool:
        if not self._connected or self._ws is None:
            return False
        if hasattr(self._ws, "closed"):
            return not bool(self._ws.closed)
        if hasattr(self._ws, "state"):
            state_val = getattr(self._ws.state, "name", str(self._ws.state))
            return str(state_val).upper() in ("OPEN", "STATE.OPEN")
        return True

    @property
    def status_info(self) -> Dict[str, Any]:
        return {
            "connected": self.is_connected,
            "host": self.host,
            "port": self.port,
            "current_action": self.current_action,
            "current_expression": self.current_expression,
            "messages_sent": self.messages_sent,
        }

    async def connect(self, host: Optional[str] = None, port: Optional[int] = None, key: Optional[str] = None) -> bool:
        if host:
            self.host = host
        if port is not None:
            self.port = port
        if key is not None:
            self.api_key = key

        ws_url = f"ws://{self.host}:{self.port}"
        try:
            self._ws = await asyncio.wait_for(
                websockets.connect(ws_url, ping_interval=10, ping_timeout=5),
                timeout=1.5,
            )
            self._connected = True
            logger.info(f"RealVNyanAdapter successfully connected to VNyan at {ws_url}!")
            return True
        except Exception as e:
            logger.info(
                f"VNyan not detected at {ws_url} ({e}). "
                "RealVNyanAdapter operating in Standalone/Overlay mode (will auto-reconnect when VNyan opens)."
            )
            self._connected = False
            self._ws = None
            self._start_background_reconnect()
            return True

    def _start_background_reconnect(self) -> None:
        if self._reconnect_task is None or self._reconnect_task.done():
            self._reconnect_task = asyncio.create_task(self._reconnect_loop())

    async def _reconnect_loop(self) -> None:
        ws_url = f"ws://{self.host}:{self.port}"
        retry_count = 0
        while not self.is_connected:
            try:
                await asyncio.sleep(5.0)
                retry_count += 1
                self._ws = await asyncio.wait_for(
                    websockets.connect(ws_url, ping_interval=10, ping_timeout=5),
                    timeout=1.5,
                )
                self._connected = True
                logger.info(f"RealVNyanAdapter auto-reconnected to VNyan at {ws_url}! (after {retry_count} attempts)")
                break
            except asyncio.CancelledError:
                break
            except Exception as e:
                # Log a visible warning every 12 retries (every 60s) to keep operator informed without spamming
                if retry_count % 12 == 1:
                    logger.warning(
                        f"RealVNyanAdapter reconnecting to VNyan at {ws_url}... (attempt #{retry_count}: {e}). "
                        "MC avatar animations paused until VNyan WebSocket is online."
                    )
                else:
                    logger.debug(f"VNyan reconnect attempt #{retry_count} failed: {e}")

    async def disconnect(self) -> None:
        if self._reconnect_task and not self._reconnect_task.done():
            self._reconnect_task.cancel()
            try:
                await self._reconnect_task
            except (asyncio.CancelledError, Exception):
                pass
            self._reconnect_task = None
        if self._ws:
            try:
                await self._ws.close()
            except Exception as e:
                logger.debug(f"Error closing VNyan websocket: {e}")
        self._ws = None
        self._connected = False
        logger.info("RealVNyanAdapter disconnected.")

    async def trigger_action(self, action_name: str, parameters: Optional[Dict[str, Any]] = None) -> bool:
        """
        Send animation trigger to VNyan node graph and update MC state.
        Common actions: GREETING, POINT_CART, CELEBRATE, FLASH_SALE, IDLE.
        """
        self.current_action = action_name
        self.action_history.append(action_name)
        if len(self.action_history) > 50:
            self.action_history.pop(0)

        payload = {
            "action": "trigger",
            "name": action_name,
            "value": 1.0,
            "params": parameters or {},
        }
        return await self._send_payload(payload)

    async def set_expression(self, expression_name: str, duration_s: float = 0.0) -> bool:
        """
        Set facial expression in VNyan (e.g. HAPPY, SMILE, SURPRISED, THINKING).
        """
        self.current_expression = expression_name
        payload = {
            "action": "expression",
            "name": expression_name,
            "duration": duration_s,
        }
        return await self._send_payload(payload)

    async def set_hotkey(self, hotkey_name: str) -> bool:
        """
        Trigger VNyan hotkey.
        """
        payload = {
            "action": "hotkey",
            "name": hotkey_name,
        }
        return await self._send_payload(payload)

    async def _send_payload(self, payload: Dict[str, Any]) -> bool:
        self.messages_sent += 1
        if self.is_connected and self._ws:
            try:
                msg_str = json.dumps(payload, ensure_ascii=False)
                await self._ws.send(msg_str)
                logger.debug(f"[RealVNyanAdapter] Sent: {msg_str}")
                return True
            except Exception as e:
                logger.warning(f"[RealVNyanAdapter] Failed to send WebSocket message: {e}")
                self._connected = False
                self._ws = None
                self._start_background_reconnect()
                return False
        return True
