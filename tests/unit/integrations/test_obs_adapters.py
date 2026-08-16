"""
Unit tests for OBS Adapters and OBSExecutor.
"""

import unittest

from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_request import ActionRequest
from autolive.integrations.obs.mock_obs_adapter import MockOBSAdapter
from autolive.execution.obs_executor import OBSExecutor


class TestOBSAdapters(unittest.IsolatedAsyncioTestCase):

    async def test_obs_adapter_and_executor(self):
        client = MockOBSAdapter()
        await client.connect()
        self.assertTrue(client.is_connected)

        executor = OBSExecutor(client)

        # Switch scene action
        act_scene = ActionRequest.create(
            "SWITCH_SCENE",
            ActionDomain.OBS,
            AudioPriority.TTS_TIMELINE,
            {"scene": "PRODUCT_CLOSEUP"},
        )
        await executor.execute(act_scene)
        self.assertEqual(client.current_scene, "PRODUCT_CLOSEUP")
        self.assertIn("PRODUCT_CLOSEUP", client.switch_history)

        # Set source visibility action
        act_vis = ActionRequest.create(
            "SET_VISIBILITY",
            ActionDomain.OBS,
            AudioPriority.TTS_TIMELINE,
            {"source": "LED_PROMO_BANNER", "visible": True, "target_scene": "PRODUCT_CLOSEUP"},
        )
        await executor.execute(act_vis)
        self.assertTrue(client.source_visibility.get("PRODUCT_CLOSEUP:LED_PROMO_BANNER"))

        # Update input settings (e.g. LED text price)
        act_text = ActionRequest.create(
            "UPDATE_LED_TEXT",
            ActionDomain.OBS,
            AudioPriority.TTS_TIMELINE,
            {"input": "LED_PRICE_TEXT", "settings": {"text": "299.000đ"}},
        )
        await executor.execute(act_text)
        self.assertEqual(client.input_settings["LED_PRICE_TEXT"]["text"], "299.000đ")

        await client.disconnect()
        self.assertFalse(client.is_connected)


if __name__ == "__main__":
    unittest.main()
