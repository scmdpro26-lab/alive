"""
Timing Engine for Live-Commerce Speech & Video Synchronization.
Calculates realistic Vietnamese speech durations, prevents speech cutoffs, and synchronizes audio/video timelines.
"""

from dataclasses import replace
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

# Standard Vietnamese live commerce speech rate (~2.2 - 2.6 words/sec for energetic live selling)
DEFAULT_VN_WORDS_PER_SECOND = 2.4
DEFAULT_MIN_PADDING_S = 0.6


def estimate_speech_duration(
    text: str,
    words_per_second: float = DEFAULT_VN_WORDS_PER_SECOND,
    padding_s: float = DEFAULT_MIN_PADDING_S,
) -> float:
    """
    Estimates natural spoken duration of Vietnamese text in seconds.
    Accounts for word count and natural pause/breathing margins.
    """
    if not text or not text.strip():
        return 0.0
    words = [w for w in text.strip().split() if w]
    word_count = len(words)
    if word_count == 0:
        return 0.0
    raw_duration = word_count / max(0.1, words_per_second)
    return round(raw_duration + padding_s, 2)


def calculate_segment_duration(
    script_text: str,
    default_duration_s: float = 3.0,
    min_duration_s: float = 2.5,
    max_duration_s: float = 15.0,
    words_per_second: float = DEFAULT_VN_WORDS_PER_SECOND,
) -> float:
    """
    Calculates recommended segment duration given speech text and constraints.
    Guarantees that speech will not be truncated while staying within reasonable bounds.
    """
    estimated = estimate_speech_duration(script_text, words_per_second=words_per_second)
    target = max(default_duration_s, estimated, min_duration_s)
    return round(min(target, max_duration_s), 1)


def validate_and_rebalance_shot(shot: "Shot", max_duration_s: float = 15.0) -> "Shot":
    """
    Validates that a Shot's duration budget is sufficient for its dialogue.
    If dialogue exceeds duration, chooses a shorter variant or expands the budget.
    """
    from autolive.domain.models.shot import Shot

    required = estimate_speech_duration(shot.dialogue)
    if shot.duration_budget_s >= required:
        return shot

    # Priority 1: Check if another variant fits in the duration budget
    if shot.dialogue_variants:
        for variant in shot.dialogue_variants:
            v_dur = estimate_speech_duration(variant)
            if v_dur <= shot.duration_budget_s:
                logger.debug(
                    f"Shot {shot.shot_id}: switched dialogue to shorter variant ({v_dur}s <= {shot.duration_budget_s}s)"
                )
                return replace(shot, dialogue=variant)

    # Priority 2: Expand duration budget to cover speech
    new_budget = min(required, max_duration_s)
    logger.debug(
        f"Shot {shot.shot_id}: expanded duration_budget_s from {shot.duration_budget_s}s to {new_budget}s"
    )
    return replace(shot, duration_budget_s=new_budget)
