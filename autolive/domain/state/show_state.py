"""
ShowState: Single Source of Truth for Live Session with Strict Field Ownership.
"""

from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Dict, Optional, Any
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


class LiveSceneType(str, Enum):
    INTRO = "INTRO"
    NORMAL_LIVE = "NORMAL_LIVE"
    PRODUCT_SHOWCASE = "PRODUCT_SHOWCASE"
    COMMENT_RESPONSE = "COMMENT_RESPONSE"
    PROMOTION = "PROMOTION"
    SOCIAL_PROOF = "SOCIAL_PROOF"
    OUTRO = "OUTRO"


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
    """Owned exclusively by ShowEngine / Director / Operator (Invariant A2)."""
    show_id: str = "DEFAULT_SHOW"
    scene_name: str = "MAIN_SCENE"
    show_mode: ShowMode = ShowMode.AUTO
    live_status: LiveStatus = LiveStatus.IDLE
    current_scene: LiveSceneType = LiveSceneType.NORMAL_LIVE
    scene_payload: dict = field(default_factory=dict)
    started_at: Optional[float] = None


@dataclass(frozen=True)
class MCPerformerSlice:
    """Owned exclusively by MCExecutor (Invariant A2)."""
    mc_state: MCState = MCState.IDLE
    current_mc_action_id: Optional[str] = None
    mc_mode: str = "DEFAULT"
    position: str = "BOTTOM_RIGHT"  # BOTTOM_RIGHT, BOTTOM_LEFT, PIP_TOP_RIGHT, CENTER
    floating_mode: str = "AUTO_ROAM"  # FIXED, AUTO_ROAM, ORGANIC_HOVER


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
class StudioConfigSlice:
    """Configuration set in Studio pre-live room with full persistence & sync."""
    shop_name: str = "SCMD FASHION STORE"
    shop_slogan: str = "Chuyên Thời Trang Cao Cấp"
    category_tag: str = "🔥 TOP 1 XU HƯỚNG"
    card_display_mode: str = "DORMANT"  # DORMANT, HIGHLIGHT, URGENCY
    layer1_global_layout: str = "FULL_SCREEN"  # FULL_SCREEN, PIP_CORNER, AUTO_LOOP
    layer3_mc_enabled: bool = True
    layer3_mc_position: str = "MID_RIGHT"  # MID_RIGHT, MID_LEFT, MID_CENTER
    layer3_ai_voice: str = "vi-VN-HoaiMyNeural"
    audio_bgm_track: str = "trendy_vibrant"
    audio_bgm_volume: int = 30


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
    studio_slice: StudioConfigSlice = field(default_factory=StudioConfigSlice)
    updated_at: float = field(default_factory=time.time)

    # Convenience read-only properties mapping directly to top-level attributes
    @property
    def studio_config(self) -> Dict[str, Any]:
        return {
            "shop_name": self.studio_slice.shop_name,
            "shop_slogan": self.studio_slice.shop_slogan,
            "category_tag": self.studio_slice.category_tag,
            "card_display_mode": self.studio_slice.card_display_mode,
            "layer1_global_layout": self.studio_slice.layer1_global_layout,
            "layer3_mc_enabled": self.studio_slice.layer3_mc_enabled,
            "layer3_mc_position": self.studio_slice.layer3_mc_position,
            "layer3_ai_voice": self.studio_slice.layer3_ai_voice,
            "audio_bgm_track": self.studio_slice.audio_bgm_track,
            "audio_bgm_volume": self.studio_slice.audio_bgm_volume,
        }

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
    def current_scene(self) -> LiveSceneType:
        return self.show_slice.current_scene

    @property
    def scene_payload(self) -> dict:
        return self.show_slice.scene_payload

    @property
    def mc_state(self) -> MCState:
        return self.mc_slice.mc_state

    @property
    def current_mc_action_id(self) -> Optional[str]:
        return self.mc_slice.current_mc_action_id

    @property
    def mc_position(self) -> str:
        return self.mc_slice.position

    @property
    def mc_floating_mode(self) -> str:
        return self.mc_slice.floating_mode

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
        current_scene: Optional[LiveSceneType] = None,
        scene_payload: Optional[dict] = None,
    ) -> "ShowState":
        """Owned exclusively by ShowEngine / Director / Operator."""
        new_show = replace(
            self.show_slice,
            show_id=show_id if show_id is not None else self.show_slice.show_id,
            scene_name=scene_name if scene_name is not None else self.show_slice.scene_name,
            show_mode=show_mode if show_mode is not None else self.show_slice.show_mode,
            live_status=live_status if live_status is not None else self.show_slice.live_status,
            current_scene=current_scene if current_scene is not None else self.show_slice.current_scene,
            scene_payload=scene_payload if scene_payload is not None else self.show_slice.scene_payload,
        )
        return replace(self, show_slice=new_show, updated_at=time.time())

    def with_mc_update(
        self,
        mc_state: Optional[MCState] = None,
        action_id: Optional[str] = None,
        mc_mode: Optional[str] = None,
        position: Optional[str] = None,
        floating_mode: Optional[str] = None,
    ) -> "ShowState":
        """Owned exclusively by MCExecutor & Control Plane."""
        new_mc = replace(
            self.mc_slice,
            mc_state=mc_state if mc_state is not None else self.mc_slice.mc_state,
            current_mc_action_id=action_id if action_id is not None else self.mc_slice.current_mc_action_id,
            mc_mode=mc_mode if mc_mode is not None else self.mc_slice.mc_mode,
            position=position if position is not None else self.mc_slice.position,
            floating_mode=floating_mode if floating_mode is not None else self.mc_slice.floating_mode,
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

    def with_studio_update(
        self,
        shop_name: Optional[str] = None,
        shop_slogan: Optional[str] = None,
        category_tag: Optional[str] = None,
        card_display_mode: Optional[str] = None,
        layer1_global_layout: Optional[str] = None,
        layer3_mc_enabled: Optional[bool] = None,
        layer3_mc_position: Optional[str] = None,
        layer3_ai_voice: Optional[str] = None,
        audio_bgm_track: Optional[str] = None,
        audio_bgm_volume: Optional[int] = None,
    ) -> "ShowState":
        """Owned exclusively by Studio Configuration."""
        new_studio = replace(
            self.studio_slice,
            shop_name=shop_name if shop_name is not None else self.studio_slice.shop_name,
            shop_slogan=shop_slogan if shop_slogan is not None else self.studio_slice.shop_slogan,
            category_tag=category_tag if category_tag is not None else self.studio_slice.category_tag,
            card_display_mode=card_display_mode if card_display_mode is not None else self.studio_slice.card_display_mode,
            layer1_global_layout=layer1_global_layout if layer1_global_layout is not None else self.studio_slice.layer1_global_layout,
            layer3_mc_enabled=layer3_mc_enabled if layer3_mc_enabled is not None else self.studio_slice.layer3_mc_enabled,
            layer3_mc_position=layer3_mc_position if layer3_mc_position is not None else self.studio_slice.layer3_mc_position,
            layer3_ai_voice=layer3_ai_voice if layer3_ai_voice is not None else self.studio_slice.layer3_ai_voice,
            audio_bgm_track=audio_bgm_track if audio_bgm_track is not None else self.studio_slice.audio_bgm_track,
            audio_bgm_volume=audio_bgm_volume if audio_bgm_volume is not None else self.studio_slice.audio_bgm_volume,
        )
        return replace(self, studio_slice=new_studio, updated_at=time.time())

