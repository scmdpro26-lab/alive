"""
User Name Sanitizer: Cleans, sanitizes, and moderates user display names / nicknames
from external webhook payloads (e.g. TikTok Live) before being fed into IntentEngine,
ResponsePlanner, AdvisoryEngine, and EdgeTTS.

Guarantees:
- Strips emojis, control characters, and non-Vietnamese/Latin symbols.
- Caps length (min 2, max 20 chars).
- Rejects spam links, domains, and phone numbers.
- Filters profanity, vulgarity, leetspeak, gambling, and sensitive terms.
- Returns safe default or None if invalid.
"""

import re
import unicodedata
from typing import Optional, Set


class UserNameSanitizer:
    """
    High-performance sanitizer and content filter for live viewer names.
    """

    # Allowed characters: alphanumeric, Vietnamese accented characters, and single space
    _ALLOWED_PATTERN = re.compile(
        r"[^a-zA-Z0-9\sàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ"
        r"ÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ_-]",
        re.UNICODE,
    )

    # Spam & Link Detection Patterns
    _SPAM_PATTERNS = [
        re.compile(r"(?:https?://|www\.)[^\s]+", re.IGNORECASE),
        re.compile(r"\b[a-zA-Z0-9_-]+\.(?:com|vn|net|org|io|me|top|xyz|fun|cc|live|info|club)\b", re.IGNORECASE),
        re.compile(r"\b(?:zalo|t\.me|telegram|fb\.com|facebook|viber|tiktok\.com)\b", re.IGNORECASE),
        re.compile(r"(?:\+?84|0)[\s.-]?[35789](?:[\s.-]?\d){8}", re.IGNORECASE),  # VN Phone numbers
        re.compile(r"\d{7,}", re.IGNORECASE),  # Continuous 7+ digits
    ]

    # Profanity & Sensitive Keywords (Normalized unaccented lowercase tokens & full phrases)
    _PROFANITY_WORDS: Set[str] = {
        # Vulgarities & slurs (unaccented)
        "dm", "dcm", "dkm", "đm", "đcm", "đkm", "vcl", "vl", "vcc", "cl", "clgt",
        "cmm", "cmn", "cmnl", "dume", "duma", "du ma", "du me", "du con me",
        "dit", "dit me", "dit me may", "dit cha", "dit ba",
        "lon", "lồn", "cac", "cặc", "cak", "buoi", "buồi", "chim to", "dai",
        "cho chet", "suc vat", "oc cho", "ngu lon", "ngu nhu cho",
        "di", "cave", "pho", "phò", "gai goi", "gái gọi", "lam tinh", "chich", "xoac",
        # Gambling & scam terms
        "nha cai", "tai xiu", "kubet", "ku bet", "thabet", "88bet", "shbet",
        "sunwin", "go88", "baccarat", "casino", "lua dao", "scam", "bip",
        # Sensitive / 18+
        "sex", "jav", "hentai", "khieu dam", "dam dang",
    }

    _PROFANITY_EXACT_ACCENTED: Set[str] = {
        "đụ má", "đụ mẹ", "đụ", "địt", "địt mẹ", "địt cụ", "địt bà",
        "lồn", "cặc", "buồi", "dái", "súc vật", "óc chó", "chó chết",
        "đĩ", "phò", "gái gọi", "thủ dâm", "lừa đảo", "nhà cái", "tài xỉu",
    }

    @classmethod
    def _strip_accents(cls, text: str) -> str:
        """Remove Vietnamese accents for robust profanity pattern matching."""
        # Replace 'đ' / 'Đ'
        text = text.replace("đ", "d").replace("Đ", "D")
        nfkd_form = unicodedata.normalize("NFKD", text)
        return "".join([c for c in nfkd_form if not unicodedata.combining(c)])

    @classmethod
    def sanitize(cls, raw_name: Optional[str], default: Optional[str] = None) -> Optional[str]:
        """
        Sanitizes the raw display name.
        If valid: returns cleaned, safe string (length between 2 and 20).
        If invalid/troll/vulgar/empty: returns default (or None).
        """
        if not raw_name or not isinstance(raw_name, str):
            return default

        # 1. Clean unicode, emojis, control chars
        cleaned = cls._ALLOWED_PATTERN.sub(" ", raw_name)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()

        # 2. Check length constraints
        if len(cleaned) < 2:
            return default

        # Limit max length to 20 chars
        if len(cleaned) > 20:
            cleaned = cleaned[:20].strip()
            if len(cleaned) < 2:
                return default

        # 3. Check for spam / link / phone number
        for pattern in cls._SPAM_PATTERNS:
            if pattern.search(raw_name) or pattern.search(cleaned):
                return default

        # 4. Check for profanity / sensitive words
        lower_cleaned = cleaned.lower()
        lower_unaccented = cls._strip_accents(lower_cleaned)

        # Single-letter spacing normalization for leetspeak: "d m" -> "dm", "v c l" -> "vcl"
        merged_unaccented = re.sub(r"\b([a-z0-9])\s+([a-z0-9])\b", r"\1\2", lower_unaccented)
        merged_unaccented = re.sub(r"\b([a-z0-9])\s+([a-z0-9])\b", r"\1\2", merged_unaccented)

        # Also remove punctuation/spaces inside for leetspeak checking (e.g., "d.m", "d m", "v_c_l")
        collapsed_unaccented = re.sub(r"[\s_-]+", "", lower_unaccented)

        # Check accented exact phrases
        for bad_phrase in cls._PROFANITY_EXACT_ACCENTED:
            if bad_phrase in lower_cleaned:
                return default

        # Check tokens in unaccented words (both raw words and merged single-letter words)
        words = set(lower_unaccented.split()) | set(merged_unaccented.split())
        for word in words:
            if word in cls._PROFANITY_WORDS:
                return default

        # Check full phrases or collapsed leetspeak
        for bad_word in cls._PROFANITY_WORDS:
            bad_collapsed = bad_word.replace(" ", "")
            if bad_word in lower_unaccented or bad_word in merged_unaccented or bad_collapsed in collapsed_unaccented:
                # If word is very short (e.g., "di", "cl", "dm"), only match exact word or token
                if len(bad_collapsed) <= 2:
                    if bad_word in words or collapsed_unaccented == bad_collapsed:
                        return default
                else:
                    return default

        return cleaned
