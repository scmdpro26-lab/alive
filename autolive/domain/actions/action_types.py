"""
Action domain, priority, verdict, and lifecycle state enums.
"""

from enum import Enum, IntEnum


class ActionDomain(str, Enum):
    AUDIO = "AUDIO"
    MC = "MC"
    OBS = "OBS"
    SCENE = "SCENE"
    UI = "UI"
    COMMERCE = "COMMERCE"


class AudioBusType(str, Enum):
    VIDEO = "VIDEO"
    MC = "MC"
    MUSIC = "MUSIC"
    SFX = "SFX"
    AMBIENT = "AMBIENT"
    MASTER = "MASTER"


class AudioFocusState(str, Enum):
    GRANTED = "GRANTED"
    QUEUED = "QUEUED"
    DUCKED = "DUCKED"
    PREEMPTED = "PREEMPTED"
    DENIED = "DENIED"
    RELEASED = "RELEASED"


class AudioPriority(IntEnum):
    """
    Priority rankings (Lower number = Higher priority).
    Never invert these rankings.
    """
    EMERGENCY = 0           # Dừng khẩn cấp
    CRITICAL_ORDER = 1      # Ngắt tất cả hành động thấp hơn
    VIDEO_SPEECH = 1        # Video có lời nói (đồng cấp CRITICAL_ORDER)
    MAJOR_GIFT = 2          # Ngắt priority 3-10
    TTS_INTERACTIVE = 3     # Queue nếu 1-2 đang chạy
    COMMENT_REPLY = 3       # Trả lời bình luận
    TTS_TIMELINE = 4        # Pause khi 1-3 xuất hiện
    SOCIAL_CHIME = 5        # Chống spam
    LIKE_EFFECT = 6         # Có thể drop
    VIDEO_BROLL = 7         # Video b-roll nền
    BGM_ATMOSPHERE = 8      # Nhạc nền không lời
    BGM_DUCK = 10           # Ducking volume


class ActionVerdict(str, Enum):
    EXECUTE_NOW = "EXECUTE_NOW"
    QUEUED = "QUEUED"
    INTERRUPT_AND_EXECUTE = "INTERRUPT_AND_EXECUTE"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"


class ActionLifecycleState(str, Enum):
    """
    Formal Action Lifecycle State Machine transitions:
    CREATED -> REQUESTED -> (QUEUED | EXECUTING | REJECTED | EXPIRED | CANCELLED)
    EXECUTING -> (COMPLETED | INTERRUPTED | CANCELLED | FAILED)
    INTERRUPTED -> (RESUMED | EXPIRED | CANCELLED)
    RESUMED -> EXECUTING
    """
    CREATED = "CREATED"
    REQUESTED = "REQUESTED"
    QUEUED = "QUEUED"
    EXECUTING = "EXECUTING"
    INTERRUPTED = "INTERRUPTED"
    RESUMED = "RESUMED"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"
