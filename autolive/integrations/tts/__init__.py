"""
TTS Integrations Package.
"""

from autolive.integrations.tts.base_provider import TTSProviderInterface
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider
from autolive.integrations.tts.canned_responses import CANNED_RESPONSES, get_canned_fallback

__all__ = [
    "TTSProviderInterface",
    "MockTTSProvider",
    "CANNED_RESPONSES",
    "get_canned_fallback",
]
