"""
Mock TTS Provider for offline testing and fallback simulation.
"""

from typing import Dict, List, Optional
import asyncio
import logging

from autolive.integrations.tts.base_provider import TTSProviderInterface

logger = logging.getLogger(__name__)


class MockTTSProvider(TTSProviderInterface):
    """
    Simulates speech synthesis with configurable latency or simulated error.
    """

    def __init__(self, simulate_failure: bool = False, synthesis_delay_s: float = 0.01):
        self.simulate_failure: bool = simulate_failure
        self.synthesis_delay_s: float = synthesis_delay_s
        self.synthesized_history: List[str] = []

    @property
    def provider_name(self) -> str:
        return "MockTTS"

    async def synthesize(
        self,
        text: str,
        voice_id: Optional[str] = None,
        rate: str = "+0%",
        pitch: str = "+0Hz",
        output_filepath: Optional[str] = None,
    ) -> bytes:
        if self.simulate_failure:
            logger.error(f"MockTTSProvider simulated failure for text: '{text}'")
            raise RuntimeError(f"TTS Vendor API Error (Simulated): {text}")

        if self.synthesis_delay_s > 0:
            await asyncio.sleep(self.synthesis_delay_s)

        self.synthesized_history.append(text)
        # Return fake dummy WAV header / audio byte sequence
        dummy_audio = f"[DUMMY_AUDIO:{text}]".encode("utf-8")
        if output_filepath:
            with open(output_filepath, "wb") as f:
                f.write(dummy_audio)

        return dummy_audio

    def get_available_voices(self) -> List[Dict[str, str]]:
        return [
            {"voice_id": "vi-VN-HoaiMyNeural", "name": "Hoài My (Nữ)", "lang": "vi-VN"},
            {"voice_id": "vi-VN-NamMinhNeural", "name": "Nam Minh (Nam)", "lang": "vi-VN"},
        ]
