"""
The Single Audio Authority of A-Live.
Arbitrates foreground audio ownership, manages discrete audio buses (Video, MC, Music, SFX),
calculates smooth gain envelopes for ducking, and provides comprehensive observability logs.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
import time
import logging
from collections import deque

from autolive.domain.actions.action_types import (
    AudioBusType,
    AudioPriority,
    AudioFocusState,
)

logger = logging.getLogger("autolive.audio_director")


@dataclass
class AudioFocusRequest:
    """Represents an explicit audio focus acquisition request from any subsystem."""
    request_id: str
    bus: AudioBusType
    priority: AudioPriority
    source: str = "SYSTEM"
    duration_s: float = 3.0
    can_duck_music: bool = True
    can_duck_sfx: bool = False
    is_speech: bool = True
    resumable: bool = True
    payload: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)

    @property
    def is_expired(self) -> bool:
        ttl = self.payload.get("ttl_seconds", 30.0)
        return (time.time() - self.created_at) > ttl


@dataclass
class AudioFocusDecision:
    """Result of Audio Director focus arbitration."""
    request_id: str
    state: AudioFocusState
    bus: AudioBusType
    foreground_owner: Optional[str]
    bus_volumes: Dict[str, float]
    ducking_envelope: Dict[str, Any]
    reason: str
    preempted_request_id: Optional[str] = None


@dataclass
class AudioLogEntry:
    """Structured audit log entry for real-time audio observability."""
    timestamp: float
    iso_time: str
    request_id: str
    bus: str
    priority: int
    source: str
    decision: str
    current_owner: Optional[str]
    volumes: Dict[str, float]
    reason: str


class AudioDirector:
    """
    The Single Audio Authority of S-Live.
    Guarantees:
      1. One clear live experience: No overlapping competing speeches.
      2. Video speech priority: Video is foreground primary content when speaking.
      3. MC interaction focus: MC is interaction-first, prioritizing viewer comments.
      4. Smooth BGM ducking: Continuous music layer that yields seamlessly with attack/release envelopes.
      5. SFX accents: Crisp, non-intrusive sound effects without speech degradation.
      6. Observability: Full telemetry on who requested, who won, who ducked, and why.
    """

    def __init__(
        self,
        default_music_volume: float = 0.65,
        default_duck_volume: float = 0.12,
        default_video_volume: float = 0.85,
        default_mc_volume: float = 1.00,
        default_sfx_volume: float = 0.75,
        max_log_entries: int = 1000,
    ):
        self.nominal_volumes: Dict[AudioBusType, float] = {
            AudioBusType.VIDEO: default_video_volume,
            AudioBusType.MC: default_mc_volume,
            AudioBusType.MUSIC: default_music_volume,
            AudioBusType.SFX: default_sfx_volume,
            AudioBusType.AMBIENT: 0.30,
            AudioBusType.MASTER: 1.00,
        }
        self.duck_target_volumes: Dict[AudioBusType, float] = {
            AudioBusType.MUSIC: default_duck_volume,
            AudioBusType.SFX: 0.40,
            AudioBusType.VIDEO: 0.25,
            AudioBusType.AMBIENT: 0.05,
        }

        # Active focus holders per bus
        self._active_focus: Dict[AudioBusType, Optional[AudioFocusRequest]] = {
            bus: None for bus in AudioBusType
        }
        # Pending resume / wait queues per bus
        self._focus_queues: Dict[AudioBusType, deque[AudioFocusRequest]] = {
            bus: deque() for bus in AudioBusType
        }

        # Current foreground owner
        self._foreground_owner: Optional[str] = None
        self._foreground_bus: Optional[AudioBusType] = None
        self._foreground_acquired_at: float = 0.0

        # Current live volume gains
        self._current_volumes: Dict[AudioBusType, float] = dict(self.nominal_volumes)

        # Observability logs (bounded memory)
        self._max_log_entries = max_log_entries
        self._audit_logs: deque[AudioLogEntry] = deque(maxlen=max_log_entries)

        # Focus change callbacks (e.g. for Web Audio / OBS sync)
        self._focus_change_listeners: List[Callable[[AudioFocusDecision], None]] = []

    def add_focus_listener(self, listener: Callable[[AudioFocusDecision], None]) -> None:
        self._focus_change_listeners.append(listener)

    def _notify_listeners(self, decision: AudioFocusDecision) -> None:
        for listener in self._focus_change_listeners:
            try:
                listener(decision)
            except Exception as e:
                logger.warning(f"Error in focus listener: {e}")

    # ─── Convenience Wrappers ────────────────────────────────────────────────

    def request_focus(
        self,
        request_id: str,
        bus: AudioBusType,
        priority: AudioPriority = AudioPriority.VIDEO_SPEECH,
        duration_s: float = 3.0,
        source: Optional[str] = None,
    ) -> AudioFocusDecision:
        req = AudioFocusRequest(
            request_id=request_id,
            bus=bus,
            priority=priority,
            source=source or request_id,
            duration_s=duration_s,
        )
        return self.request_audio_focus(req)

    def release_focus(self, request_id: str, bus: Optional[AudioBusType] = None) -> Optional[AudioFocusDecision]:
        return self.release_audio_focus(request_id, bus)

    # ─── Core Arbitration API ────────────────────────────────────────────────

    def request_audio_focus(self, request: AudioFocusRequest) -> AudioFocusDecision:
        """
        Main gatekeeper for all audio playback requests across all subsystems.
        Arbitrates based on bus type, priority, current foreground owner, and preemption policies.
        """
        now = time.time()
        bus = request.bus
        current_bus_active = self._active_focus.get(bus)

        # 1. Check if the requested bus is completely idle
        if current_bus_active is None:
            # Check cross-bus speech collision:
            # If request is MC speech, but Video is currently holding foreground speech focus
            if bus == AudioBusType.MC and self._foreground_bus == AudioBusType.VIDEO:
                fg_req = self._active_focus[AudioBusType.VIDEO]
                if fg_req and fg_req.priority <= AudioPriority.VIDEO_SPEECH and request.priority > AudioPriority.EMERGENCY:
                    # Video is primary content; MC speech must queue or wait
                    if request.resumable:
                        self._focus_queues[bus].append(request)
                        decision = self._create_decision(
                            request,
                            AudioFocusState.QUEUED,
                            reason=f"Queued behind foreground Video speech '{fg_req.request_id}'",
                        )
                        self._record_log(request, decision)
                        return decision
                    else:
                        decision = self._create_decision(
                            request,
                            AudioFocusState.DENIED,
                            reason=f"Rejected: Video speech '{fg_req.request_id}' currently owns foreground",
                        )
                        self._record_log(request, decision)
                        return decision

            # Grant focus on idle bus
            self._grant_focus(request)
            decision = self._create_decision(
                request,
                AudioFocusState.GRANTED,
                reason=f"Bus '{bus.value}' acquired successfully (idle)",
            )
            self._record_log(request, decision)
            self._notify_listeners(decision)
            return decision

        # 2. Bus is currently busy -> Evaluate Priority Preemption
        if request.priority < current_bus_active.priority:
            # Preemption: Higher priority interrupts active request
            preempted_id = current_bus_active.request_id
            logger.info(
                f"[AudioDirector] Preemption on {bus.value}: '{request.request_id}' (P{int(request.priority)}) "
                f"preempts '{preempted_id}' (P{int(current_bus_active.priority)})"
            )
            if current_bus_active.resumable and not current_bus_active.is_expired:
                self._focus_queues[bus].appendleft(current_bus_active)

            self._grant_focus(request)
            decision = self._create_decision(
                request,
                AudioFocusState.PREEMPTED,
                reason=f"Preempted active focus '{preempted_id}' on bus '{bus.value}'",
                preempted_request_id=preempted_id,
            )
            self._record_log(request, decision)
            self._notify_listeners(decision)
            return decision

        # 3. Cannot preempt -> Queue if resumable, else deny
        if request.resumable and not request.is_expired:
            self._focus_queues[bus].append(request)
            decision = self._create_decision(
                request,
                AudioFocusState.QUEUED,
                reason=f"Queued behind active focus '{current_bus_active.request_id}' on bus '{bus.value}'",
            )
            self._record_log(request, decision)
            return decision

        # Drop non-resumable lower-priority requests under load
        decision = self._create_decision(
            request,
            AudioFocusState.DENIED,
            reason=f"Denied: Lower priority than active '{current_bus_active.request_id}' on bus '{bus.value}'",
        )
        self._record_log(request, decision)
        return decision

    def release_audio_focus(
        self,
        request_id: str,
        bus: Optional[AudioBusType] = None,
    ) -> Optional[AudioFocusDecision]:
        """
        Notified when an audio playback finishes.
        Releases the bus and pops the next eligible request from the resume queue.
        """
        if bus is None:
            for b, act in self._active_focus.items():
                if act and act.request_id == request_id:
                    bus = b
                    break

        if bus is None:
            logger.debug(f"[AudioDirector] release_audio_focus: '{request_id}' not active on any bus")
            return None

        active = self._active_focus.get(bus)
        if active is None or active.request_id != request_id:
            logger.debug(f"[AudioDirector] release_audio_focus: '{request_id}' not active on {bus.value}")
            return None

        # Release current bus focus
        self._active_focus[bus] = None
        if self._foreground_owner == request_id:
            self._foreground_owner = None
            self._foreground_bus = None

        logger.info(f"[AudioDirector] Released focus for '{request_id}' on bus '{bus.value}'")

        # Check if another bus holds foreground or unduck BGM if no speech is active
        self._recalculate_bus_volumes()

        # Pop next valid candidate from queue
        while self._focus_queues[bus]:
            next_req = self._focus_queues[bus].popleft()
            if not next_req.is_expired:
                # Check if foreground is now available for next_req
                if next_req.bus == AudioBusType.MC and self._foreground_bus == AudioBusType.VIDEO:
                    # Still blocked, re-queue
                    self._focus_queues[bus].appendleft(next_req)
                    break

                self._grant_focus(next_req)
                resumed_decision = self._create_decision(
                    next_req,
                    AudioFocusState.GRANTED,
                    reason=f"Resumed from queue after '{request_id}' completed",
                )
                self._record_log(next_req, resumed_decision)
                self._notify_listeners(resumed_decision)
                return resumed_decision

        # Also check MC queue if Video just released foreground focus
        if bus == AudioBusType.VIDEO and self._focus_queues[AudioBusType.MC]:
            while self._focus_queues[AudioBusType.MC]:
                mc_candidate = self._focus_queues[AudioBusType.MC].popleft()
                if not mc_candidate.is_expired:
                    self._grant_focus(mc_candidate)
                    mc_decision = self._create_decision(
                        mc_candidate,
                        AudioFocusState.GRANTED,
                        reason="MC resumed after Video released foreground speech focus",
                    )
                    self._record_log(mc_candidate, mc_decision)
                    self._notify_listeners(mc_decision)
                    return mc_decision

        return None

    def emergency_mute_all(self) -> List[str]:
        """P0 Emergency safety: Immediately clears all active focus and queues."""
        cancelled = []
        for bus, act in list(self._active_focus.items()):
            if act:
                cancelled.append(act.request_id)
                self._active_focus[bus] = None

        for bus, q in self._focus_queues.items():
            while q:
                req = q.popleft()
                cancelled.append(req.request_id)

        self._foreground_owner = None
        self._foreground_bus = None
        self._current_volumes = dict(self.nominal_volumes)
        logger.warning(f"[AudioDirector] ⛔ EMERGENCY MUTE ALL: cancelled {len(cancelled)} audio requests.")
        return cancelled

    # ─── Internal Arbitration & Ducking Helpers ───────────────────────────────

    def _grant_focus(self, request: AudioFocusRequest) -> None:
        """Assign active focus on a specific bus and recalculate ducking."""
        self._active_focus[request.bus] = request
        if request.is_speech or request.priority <= AudioPriority.TTS_TIMELINE:
            self._foreground_owner = request.request_id
            self._foreground_bus = request.bus
            self._foreground_acquired_at = time.time()

        self._recalculate_bus_volumes()

    def _recalculate_bus_volumes(self) -> None:
        """
        Computes dynamic volume gains across all buses according to active speech.
        Smooth ducking envelopes are applied.
        """
        # Determine if speech is active on VIDEO or MC
        video_active = self._active_focus.get(AudioBusType.VIDEO)
        mc_active = self._active_focus.get(AudioBusType.MC)

        has_speech = (video_active and video_active.is_speech) or (mc_active and mc_active.is_speech)

        # Base nominal levels
        self._current_volumes[AudioBusType.VIDEO] = self.nominal_volumes[AudioBusType.VIDEO]
        self._current_volumes[AudioBusType.MC] = self.nominal_volumes[AudioBusType.MC]
        self._current_volumes[AudioBusType.SFX] = self.nominal_volumes[AudioBusType.SFX]
        self._current_volumes[AudioBusType.AMBIENT] = self.nominal_volumes[AudioBusType.AMBIENT]

        # Ducking calculations
        if has_speech:
            # BGM ducks smoothly to 12%
            self._current_volumes[AudioBusType.MUSIC] = self.duck_target_volumes[AudioBusType.MUSIC]
            # SFX drops slightly to 40% during speech
            self._current_volumes[AudioBusType.SFX] = self.duck_target_volumes[AudioBusType.SFX]
        else:
            # Restore BGM and SFX to full nominal
            self._current_volumes[AudioBusType.MUSIC] = self.nominal_volumes[AudioBusType.MUSIC]
            self._current_volumes[AudioBusType.SFX] = self.nominal_volumes[AudioBusType.SFX]

        # If Video Speech is active, duck MC Bus to 0
        if video_active and video_active.is_speech:
            self._current_volumes[AudioBusType.MC] = 0.0

    def _create_decision(
        self,
        request: AudioFocusRequest,
        state: AudioFocusState,
        reason: str,
        preempted_request_id: Optional[str] = None,
    ) -> AudioFocusDecision:
        # Calculate ducking envelope parameters
        envelope = {
            "attack_ms": 180,
            "hold_ms": 350,
            "release_ms": 600,
            "target_music_volume": self._current_volumes[AudioBusType.MUSIC],
            "target_video_volume": self._current_volumes[AudioBusType.VIDEO],
            "target_mc_volume": self._current_volumes[AudioBusType.MC],
            "target_sfx_volume": self._current_volumes[AudioBusType.SFX],
        }
        return AudioFocusDecision(
            request_id=request.request_id,
            state=state,
            bus=request.bus,
            foreground_owner=self._foreground_owner,
            bus_volumes={bus.value: vol for bus, vol in self._current_volumes.items()},
            ducking_envelope=envelope,
            reason=reason,
            preempted_request_id=preempted_request_id,
        )

    def _record_log(self, request: AudioFocusRequest, decision: AudioFocusDecision) -> None:
        now = time.time()
        iso = time.strftime("%H:%M:%S", time.localtime(now)) + f".{int((now % 1) * 1000):03d}"
        entry = AudioLogEntry(
            timestamp=now,
            iso_time=iso,
            request_id=request.request_id,
            bus=request.bus.value,
            priority=int(request.priority),
            source=request.source,
            decision=decision.state.value,
            current_owner=self._foreground_owner,
            volumes=dict(decision.bus_volumes),
            reason=decision.reason,
        )
        self._audit_logs.append(entry)

    # ─── Telemetry & Observability ────────────────────────────────────────────

    def get_telemetry(self) -> Dict[str, Any]:
        """Returns live real-time audio orchestration telemetry."""
        return {
            "foreground_owner": self._foreground_owner,
            "foreground_bus": self._foreground_bus.value if self._foreground_bus else None,
            "foreground_duration_s": round(time.time() - self._foreground_acquired_at, 2) if self._foreground_owner else 0.0,
            "bus_volumes": {bus.value: round(vol, 3) for bus, vol in self._current_volumes.items()},
            "active_buses": {
                bus.value: act.request_id for bus, act in self._active_focus.items() if act is not None
            },
            "queue_sizes": {
                bus.value: len(q) for bus, q in self._focus_queues.items()
            },
            "recent_logs": [
                {
                    "time": l.iso_time,
                    "request_id": l.request_id,
                    "bus": l.bus,
                    "priority": l.priority,
                    "source": l.source,
                    "decision": l.decision,
                    "owner": l.current_owner,
                    "reason": l.reason,
                }
                for l in list(self._audit_logs)[-20:]
            ],
        }
