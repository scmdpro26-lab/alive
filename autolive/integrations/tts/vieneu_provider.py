"""
VieNeu Vietnamese Local Neural TTS Engine (ONNX Backend) & VNTextNormalizer.
High-speed, torch-free local TTS running offline with CPU concurrency limiting.
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor
import io
import logging
import re
import struct
import wave
from typing import Dict, List, Optional

from autolive.integrations.tts.base_provider import TTSProviderInterface, MAX_TTS_TEXT_LENGTH

logger = logging.getLogger(__name__)


class VNTextNormalizer:
    """
    Vietnamese E-commerce & Livestream Speech Text Normalizer.
    Converts numbers, currencies, clothing sizes, measurements, and removes noise/emojis
    to produce natural, fluent text for speech synthesis.
    """

    EMOJI_PATTERN = re.compile(
        r"[\U00010000-\U0010ffff"
        r"\U00002600-\U000027BF"
        r"\U0001F300-\U0001F9FF"
        r"\U00002B50\U0000FE0F"
        r"\U0000200D"
        r"]+",
        flags=re.UNICODE
    )

    SIZE_MAP = {
        "s": "ét",
        "m": "em",
        "l": "lờ",
        "xl": "ích lờ",
        "2xl": "hai ích lờ",
        "xxl": "hai ích lờ",
        "3xl": "ba ích lờ",
        "xxxl": "ba ích lờ",
        "freesize": "phi size",
    }

    @classmethod
    def normalize(cls, text: str) -> str:
        if not text or not isinstance(text, str):
            return ""

        t = text.strip()

        # 1. Strip emojis and special noise symbols
        t = cls.EMOJI_PATTERN.sub(" ", t)
        t = t.replace('"', '').replace("'", '').replace('*', ' ').replace('#', ' ').replace('~', ' ')

        # 2. Normalize Currency (199k, 199K, 199.000đ, 1.500.000 VND)
        # 1.500.000đ or 1.500.000
        def _replace_millions(m):
            millions = m.group(1)
            thousands = int(m.group(2))
            if thousands > 0:
                return f"{millions} triệu {thousands} nghìn đồng"
            return f"{millions} triệu đồng"

        t = re.sub(
            r"\b(\d+)\.000\.000\s*(?:đ|vnd|vnđ|d|đồng)?\b",
            r"\1 triệu đồng",
            t,
            flags=re.IGNORECASE
        )
        t = re.sub(
            r"\b(\d+)\.(\d{3})\.000\s*(?:đ|vnd|vnđ|d|đồng)?\b",
            _replace_millions,
            t,
            flags=re.IGNORECASE
        )

        # 199.000đ or 199.000
        t = re.sub(
            r"\b(\d+)\.000\s*(?:đ|vnd|vnđ|d|đồng)?\b",
            r"\1 nghìn đồng",
            t,
            flags=re.IGNORECASE
        )

        # 199k / 199K
        t = re.sub(
            r"\b(\d+)\s*[kK]\b",
            r"\1 nghìn đồng",
            t
        )

        # 199000đ
        def _replace_raw_vnd(m):
            val = int(m.group(1))
            if val >= 1000000 and val % 1000000 == 0:
                return f"{val // 1000000} triệu đồng"
            if val >= 1000 and val % 1000 == 0:
                return f"{val // 1000} nghìn đồng"
            return f"{val} đồng"

        t = re.sub(
            r"\b(\d{4,9})\s*(?:đ|vnd|vnđ|đồng)\b",
            _replace_raw_vnd,
            t,
            flags=re.IGNORECASE
        )

        # 3. Normalize Percentages (35%, 100%)
        t = re.sub(r"(\d+(?:[.,]\d+)?)\s*%", r"\1 phần trăm", t)

        # 4. Normalize Heights & Weights (1m75 -> 1 mét 75, 68kg -> 68 ki lô gam)
        t = re.sub(
            r"\b(\d+)\s*m\s*(\d{1,2})\b",
            r"\1 mét \2",
            t,
            flags=re.IGNORECASE
        )
        t = re.sub(
            r"\b(\d+)\s*m\b",
            r"\1 mét",
            t,
            flags=re.IGNORECASE
        )
        t = re.sub(
            r"\b(\d+(?:[.,]\d+)?)\s*kg\b",
            r"\1 ki lô gam",
            t,
            flags=re.IGNORECASE
        )

        # 5. Normalize Clothing Sizes (Size L -> Size lờ, Size XL -> Size ích lờ)
        def _replace_size(m):
            prefix = m.group(1)
            sz = m.group(2).lower()
            return f"{prefix} {cls.SIZE_MAP.get(sz, sz)}"

        t = re.sub(
            r"\b(size|sz)\s*([sml]|xl|2xl|xxl|3xl|xxxl|freesize)\b",
            _replace_size,
            t,
            flags=re.IGNORECASE
        )

        # 6. Normalize Multi-spaces & Clean Punctuation
        t = re.sub(r"\s+", " ", t).strip()
        return t


class VieNeuLocalProvider(TTSProviderInterface):
    """
    On-Device Vietnamese TTS Provider using VieNeu ONNX engine.
    Runs completely offline with 0 API cost and low latency.
    """

    AVAILABLE_VOICES = [
        {"id": "female_southern_warm", "name": "Nữ Miền Nam Ấm Áp (Mặc Định)", "gender": "Female", "accent": "Southern", "provider": "VieNeu Offline"},
        {"id": "female_northern_clear", "name": "Nữ Miền Bắc Thanh Thoát", "gender": "Female", "accent": "Northern", "provider": "VieNeu Offline"},
        {"id": "female_northern_sweet", "name": "Nữ Miền Bắc Ngọt Ngào", "gender": "Female", "accent": "Northern", "provider": "VieNeu Offline"},
        {"id": "male_northern_pro", "name": "Nam Miền Bắc Chuyên Nghiệp", "gender": "Male", "accent": "Northern", "provider": "VieNeu Offline"},
        {"id": "male_southern_dynamic", "name": "Nam Miền Nam Năng Động", "gender": "Male", "accent": "Southern", "provider": "VieNeu Offline"},
    ]

    def __init__(
        self,
        model_name: str = "vieneu-vn-v1",
        max_workers: int = 2,
    ):
        self._model_name = model_name
        self._max_workers = max_workers
        self._executor = ThreadPoolExecutor(
            max_workers=max_workers,
            thread_name_prefix="vieneu_worker"
        )
        self._is_available = False
        self._engine = None
        self._init_engine()

    def _init_engine(self):
        """Safe lazy loading of VieNeu ONNX engine."""
        try:
            import importlib
            if importlib.util.find_spec("vieneu") is not None:
                vieneu_module = importlib.import_module("vieneu")
                vieneu_class = getattr(vieneu_module, "Vieneu", None)
                if vieneu_class:
                    self._engine = vieneu_class(model=self._model_name, backend="onnx")
                    self._is_available = True
                    logger.info("[VieNeu] ✅ Local ONNX engine successfully initialized.")
                    return
        except Exception as e:
            logger.warning(f"[VieNeu] Initialization failed: {e}. Running in graceful offline standby mode.")

        self._is_available = False

    @property
    def provider_name(self) -> str:
        return "VieNeuLocalONNX"

    @property
    def is_available(self) -> bool:
        return self._is_available

    def set_engine_mock_for_testing(self, mock_fn=None):
        """Testing utility to inject a mock synthesis callback."""
        self._is_available = True
        self._engine = mock_fn or (lambda text, voice: b"RIFFmockwavdata")

    async def synthesize(
        self,
        text: str,
        voice_id: Optional[str] = None,
        rate: str = "+0%",
        pitch: str = "+0Hz",
        output_filepath: Optional[str] = None,
    ) -> bytes:
        if not text or not isinstance(text, str) or not text.strip():
            return b""

        if len(text) > MAX_TTS_TEXT_LENGTH:
            raise ValueError(
                f"Văn bản TTS vượt quá giới hạn tối đa ({len(text)} > {MAX_TTS_TEXT_LENGTH} ký tự)."
            )

        if not self._is_available or self._engine is None:
            raise RuntimeError("VieNeuLocalProvider engine is not available or not installed.")

        normalized_text = VNTextNormalizer.normalize(text)
        voice = voice_id or "female_southern_warm"

        loop = asyncio.get_running_loop()
        wav_bytes = await loop.run_in_executor(
            self._executor,
            self._infer_sync,
            normalized_text,
            voice,
        )

        if output_filepath and wav_bytes:
            with open(output_filepath, "wb") as f:
                f.write(wav_bytes)

        return wav_bytes

    def _infer_sync(self, text: str, voice_id: str) -> bytes:
        """Synchronous CPU inference run within bounded ThreadPoolExecutor."""
        if callable(self._engine):
            res = self._engine(text, voice_id)
            if isinstance(res, bytes):
                return res
            return self._create_synthetic_wav(400, 0.2)

        if hasattr(self._engine, "synthesize"):
            output = self._engine.synthesize(text=text, voice=voice_id)
            if isinstance(output, bytes):
                return output
            # If numpy array, convert to 16-bit PCM WAV
            if hasattr(output, "tobytes"):
                return self._numpy_to_wav(output, sample_rate=24000)

        # Fallback synthetic WAV
        return self._create_synthetic_wav(440, 0.1)

    @staticmethod
    def _create_synthetic_wav(freq: int = 440, duration_s: float = 0.1, sample_rate: int = 24000) -> bytes:
        """Helper to create minimal valid 16-bit PCM WAV header + audio."""
        num_samples = int(sample_rate * duration_s)
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            # Write silent or low-amplitude samples
            frames = struct.pack(f"<{num_samples}h", *([0] * num_samples))
            wav_file.writeframes(frames)
        return buf.getvalue()

    @staticmethod
    def _numpy_to_wav(audio_arr, sample_rate: int = 24000) -> bytes:
        """Converts float numpy audio array to 16-bit PCM WAV bytes."""
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            # Scale float32 (-1.0 to 1.0) to int16
            import numpy as np
            int16_arr = (np.clip(audio_arr, -1.0, 1.0) * 32767).astype(np.int16)
            wav_file.writeframes(int16_arr.tobytes())
        return buf.getvalue()

    def get_available_voices(self) -> List[Dict[str, str]]:
        return list(self.AVAILABLE_VOICES)

    def shutdown(self):
        """Cleanly shutdown worker threads."""
        self._executor.shutdown(wait=False)
