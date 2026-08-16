"""
ShowState: Single Source of Truth for Live Session with Strict Field Ownership.
"""

from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Dict, Optional, Set
import time


class ShowMode(str, Enum):
    MANUAL = "MANUAL"
    SEMI_AUTO = "SEMI_AUTO"
    AUTO = "AUTO"
    EMERGENCY = "EMERGENCY"
    AUTONOMOUS_TIMELINE = "AUTONOMOUS_TIMELINE"


class LiveStatus(str, Enum):
    IDLE = "IDLE"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    DEGRADED = "DEGRADED"
    STOPPED = "STOPPED"


class MCState(str, Enum):
    IDLE = "IDLE"
    GREETING = "GREETING"
    PRESENT_PRODUCT = "PRESENT_PRODUCT"
    LISTENING = "LISTENING"
    REACTING = "REACTING"
    CELEBRATING = "CELEBRATING"
    CTA = "CTA"
    CLOSING = "CLOSING"


class AssistantState(str, Enum):
    IDLE = "IDLE"
    LISTENING = "LISTENING"
    UNDERSTANDING = "UNDERSTANDING"
    GENERATING = "GENERATING"
    SPEAKING = "SPEAKING"
    COOLDOWN = "COOLDOWN"


class DuckingState(str, Enum):
    NORMAL = "NORMAL"
    DUCKED = "DUCKED"


@dataclass(frozen=True)
class ProductSlice:
    """Owned exclusively by ProductEngine (Invariant A2)."""
    current_product_id: Optional[str] = None
    product_name: str = ""
    price: float = 0.0
    stock: int = 0
    promotion_id: Optional[str] = None
    discount_percent: float = 0.0


@dataclass(frozen=True)
class ShowSlice:
    """Owned exclusively by ShowEngine / Operator (Invariant A2)."""
    show_id: str = "DEFAULT_SHOW"
    scene_name: str = "MAIN_SCENE"
    show_mode: ShowMode = ShowMode.AUTO
    live_status: LiveStatus = LiveStatus.IDLE
    started_at: Optional[float] = None


@dataclass(frozen=True)
class MCPerformerSlice:
    """Owned exclusively by MCExecutor (Invariant A2)."""
    mc_state: MCState = MCState.IDLE
    current_mc_action_id: Optional[str] = None
    mc_mode: str = "DEFAULT"


@dataclass(frozen=True)
class AudioPerformerSlice:
    """Owned exclusively by AudioExecutor (Invariant A2)."""
    assistant_state: AssistantState = AssistantState.IDLE
    current_audio_action_id: Optional[str] = None
    ducking_state: DuckingState = DuckingState.NORMAL


@dataclass(frozen=True)
class ArbitrationSlice:
    """Owned exclusively by LiveDirector (Invariant A2)."""
    active_action_owners: Dict[str, str] = field(default_factory=dict)  # actuator_domain -> action_id
    current_priority_level: Optional[int] = None


@dataclass(frozen=True)
class ShowState:
    """
    Single Source of Truth representing the complete live state.
    Immutable snapshot semantics. Updates produce new immutable instances via ownership methods.
    """
    product_slice: ProductSlice = field(default_factory=ProductSlice)
    show_slice: ShowSlice = field(default_factory=ShowSlice)
    mc_slice: MCPerformerSlice = field(default_factory=MCPerformerSlice)
    audio_slice: AudioPerformerSlice = field(default_factory=AudioPerformerSlice)
    arbitration_slice: ArbitrationSlice = field(default_factory=ArbitrationSlice)
    updated_at: float = field(default_factory=time.time)

    # Convenience read-only properties mapping directly to top-level attributes
    @property
    def current_product_id(self) -> Optional[str]:
        return self.product_slice.current_product_id

    @property
    def product_name(self) -> str:
        return self.product_slice.product_name

    @property
    def price(self) -> float:
        return self.product_slice.price

    @property
    def stock(self) -> int:
        return self.product_slice.stock

    @property
    def discount_percent(self) -> float:
        return self.product_slice.discount_percent

    @property
    def show_id(self) -> str:
        return self.show_slice.show_id

    @property
    def scene_name(self) -> str:
        return self.show_slice.scene_name

    @property
    def show_mode(self) -> ShowMode:
        return self.show_slice.show_mode

    @property
    def live_status(self) -> LiveStatus:
        return self.show_slice.live_status

    @property
    def mc_state(self) -> MCState:
        return self.mc_slice.mc_state

    @property
    def current_mc_action_id(self) -> Optional[str]:
        return self.mc_slice.current_mc_action_id

    @property
    def assistant_state(self) -> AssistantState:
        return self.audio_slice.assistant_state

    @property
    def current_audio_action_id(self) -> Optional[str]:
        return self.audio_slice.current_audio_action_id

    @property
    def active_action_owners(self) -> Dict[str, str]:
        return self.arbitration_slice.active_action_owners

    # Ownership mutation methods producing new immutable ShowState instances
    def with_product_update(
        self,
        product_id: Optional[str],
        name: str,
        price: float,
        stock: int,
        promotion_id: Optional[str] = None,
        discount_percent: float = 0.0,
    ) -> "ShowState":
        """Owned exclusively by ProductEngine."""
        new_product = ProductSlice(
            current_product_id=product_id,
            product_name=name,
            price=price,
            stock=stock,
            promotion_id=promotion_id,
            discount_percent=discount_percent,
        )
        return replace(self, product_slice=new_product, updated_at=time.time())

    def with_show_update(
        self,
        show_id: Optional[str] = None,
        scene_name: Optional[str] = None,
        show_mode: Optional[ShowMode] = None,
        live_status: Optional[LiveStatus] = None,
    ) -> "ShowState":
        """Owned exclusively by ShowEngine / Operator."""
        new_show = replace(
            self.show_slice,
            show_id=show_id if show_id is not None else self.show_slice.show_id,
            scene_name=scene_name if scene_name is not None else self.show_slice.scene_name,
            show_mode=show_mode if show_mode is not None else self.show_slice.show_mode,
            live_status=live_status if live_status is not None else self.show_slice.live_status,
        )
        return replace(self, show_slice=new_show, updated_at=time.time())

    def with_mc_update(
        self,
        mc_state: MCState,
        action_id: Optional[str] = None,
        mc_mode: Optional[str] = None,
    ) -> "ShowState":
        """Owned exclusively by MCExecutor."""
        new_mc = replace(
            self.mc_slice,
            mc_state=mc_state,
            current_mc_action_id=action_id,
            mc_mode=mc_mode if mc_mode is not None else self.mc_slice.mc_mode,
        )
        return replace(self, mc_slice=new_mc, updated_at=time.time())

    def with_audio_update(
        self,
        assistant_state: AssistantState,
        action_id: Optional[str] = None,
        ducking_state: Optional[DuckingState] = None,
    ) -> "ShowState":
        """Owned exclusively by AudioExecutor."""
        new_audio = replace(
            self.audio_slice,
            assistant_state=assistant_state,
            current_audio_action_id=action_id,
            ducking_state=ducking_state if ducking_state is not None else self.audio_slice.ducking_state,
        )
        return replace(self, audio_slice=new_audio, updated_at=time.time())

    def with_arbitration_update(
        self,
        active_action_owners: Dict[str, str],
        current_priority_level: Optional[int] = None,
    ) -> "ShowState":
        """Owned exclusively by LiveDirector."""
        new_arb = ArbitrationSlice(
            active_action_owners=dict(active_action_owners),
            current_priority_level=current_priority_level,
        )
        return replace(self, arbitration_slice=new_arb, updated_at=time.time())
