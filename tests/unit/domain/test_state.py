"""
Unit tests for ShowState and Field Ownership immutability rules.
"""

import unittest
from autolive.domain.state.show_state import (
    ShowState,
    ShowMode,
    LiveStatus,
    MCState,
    AssistantState,
    DuckingState,
)


class TestDomainShowState(unittest.TestCase):

    def test_initial_state_defaults(self):
        state = ShowState()
        self.assertEqual(state.live_status, LiveStatus.IDLE)
        self.assertEqual(state.show_mode, ShowMode.AUTO)
        self.assertEqual(state.mc_state, MCState.IDLE)
        self.assertEqual(state.assistant_state, AssistantState.IDLE)
        self.assertIsNone(state.current_product_id)

    def test_field_ownership_mutations(self):
        initial = ShowState()

        # ProductEngine update
        with_prod = initial.with_product_update(
            product_id="SKU_POLO_01",
            name="Áo Polo Thể Thao",
            price=299000.0,
            stock=50,
            discount_percent=20.0,
        )
        self.assertEqual(with_prod.current_product_id, "SKU_POLO_01")
        self.assertEqual(with_prod.price, 299000.0)
        self.assertEqual(with_prod.stock, 50)
        # Verify original state is untouched (immutability)
        self.assertIsNone(initial.current_product_id)

        # ShowEngine update
        with_show = with_prod.with_show_update(
            show_id="LIVE_SESSION_01",
            scene_name="STUDIO_PROMO",
            live_status=LiveStatus.RUNNING,
        )
        self.assertEqual(with_show.show_id, "LIVE_SESSION_01")
        self.assertEqual(with_show.scene_name, "STUDIO_PROMO")
        self.assertEqual(with_show.live_status, LiveStatus.RUNNING)

        # MCExecutor update
        with_mc = with_show.with_mc_update(
            mc_state=MCState.PRESENT_PRODUCT,
            action_id="act_mc_001",
        )
        self.assertEqual(with_mc.mc_state, MCState.PRESENT_PRODUCT)
        self.assertEqual(with_mc.current_mc_action_id, "act_mc_001")

        # AudioExecutor update
        with_audio = with_mc.with_audio_update(
            assistant_state=AssistantState.SPEAKING,
            action_id="act_audio_001",
            ducking_state=DuckingState.DUCKED,
        )
        self.assertEqual(with_audio.assistant_state, AssistantState.SPEAKING)
        self.assertEqual(with_audio.current_audio_action_id, "act_audio_001")
        self.assertEqual(with_audio.audio_slice.ducking_state, DuckingState.DUCKED)

        # LiveDirector update
        with_arb = with_audio.with_arbitration_update(
            active_action_owners={"AUDIO": "act_audio_001", "MC": "act_mc_001"},
            current_priority_level=3,
        )
        self.assertEqual(with_arb.active_action_owners["AUDIO"], "act_audio_001")
        self.assertEqual(with_arb.arbitration_slice.current_priority_level, 3)


if __name__ == "__main__":
    unittest.main()
