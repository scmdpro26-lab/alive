"""
TTS Provider Abstract Interface.
Decouples speech synthesis vendors (EdgeTTS, FPT, ElevenLabs, OpenAI, Local VITS) from the core system.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

MAX_TTS_TEXT_LENGTH: int = 1500


class TTSProviderInterface(ABC):
    """
    Abstract interface for TTS voice engines.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        pass

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        voice_id: Optional[str] = None,
        rate: str = "+0%",
        pitch: str = "+0Hz",
        output_filepath: Optional[str] = None,
    ) -> bytes:
        """
        Synthesize text into audio bytes (MP3/WAV/PCM) or write to output_filepath.
        Raises exception on failure to trigger Circuit Breaker fallback.
        """
        pass

    @abstractmethod
    def get_available_voices(self) -> List[Dict[str, str]]:
        """Returns list of supported voices with language and gender metadata."""
        pass
