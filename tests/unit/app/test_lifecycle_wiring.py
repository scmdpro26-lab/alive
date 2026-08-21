"""
Unit tests for SystemContainer DI Wiring and Lifecycle.
Verifies that all Real production adapters and engines are wired correctly.
"""

import unittest

from autolive.app.lifecycle import SystemContainer, system
from autolive.integrations.tiktok.real_adapter import RealTikTokLiveAdapter
from autolive.integrations.vnyan.real_adapter import RealVNyanAdapter
from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider
from autolive.integrations.obs.obs_ws_adapter import OBSWebSocketAdapter
from autolive.execution.audio_executor import AudioExecutor
from autolive.execution.mc_executor import MCExecutor
from autolive.execution.obs_executor import OBSExecutor


class TestLifecycleWiring(unittest.TestCase):

    def test_global_system_container_real_adapters_wiring(self):
        """Test global system container has all real production adapters."""
        self.assertIsInstance(system.tiktok_adapter, RealTikTokLiveAdapter)
        self.assertIsInstance(system.vnyan_adapter, RealVNyanAdapter)
        self.assertIsInstance(system.tts_provider, EdgeTTSProvider)
        self.assertIsInstance(system.obs_client, OBSWebSocketAdapter)

    def test_executors_wired_to_real_providers(self):
        """Test executors are wired to real production adapters."""
        self.assertIsInstance(system.audio_exec, AudioExecutor)
        self.assertIsInstance(system.audio_exec.tts_provider, EdgeTTSProvider)

        self.assertIsInstance(system.mc_exec, MCExecutor)
        self.assertIsInstance(system.mc_exec.vnyan_adapter, RealVNyanAdapter)

        self.assertIsInstance(system.obs_exec, OBSExecutor)
        self.assertIsInstance(system.obs_exec.obs_client, OBSWebSocketAdapter)

    def test_isolated_container_instantiation(self):
        """Test instantiating a clean SystemContainer."""
        container = SystemContainer()
        self.assertIsInstance(container.tiktok_adapter, RealTikTokLiveAdapter)
        self.assertIsInstance(container.vnyan_adapter, RealVNyanAdapter)
        self.assertIsInstance(container.tts_provider, EdgeTTSProvider)
        self.assertIsInstance(container.obs_client, OBSWebSocketAdapter)


if __name__ == "__main__":
    unittest.main()
