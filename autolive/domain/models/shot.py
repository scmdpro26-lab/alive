"""
Canonical Domain Models for Shot Planning and AI Video Generation.
Defines single sources of truth for ProductFacts, PersonaRef, CameraSpec, ContinuityConstraints, Shot, and CompiledPrompt.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional


class ProductCategory(str, Enum):
    FASHION = "fashion"
    HOME = "home"
    FOOD = "food"
    TECH = "tech"
    FOOTWEAR = "footwear"
    COSMETICS = "cosmetics"
    GENERAL = "general"


@dataclass(frozen=True)
class ProductFacts:
    """Single source of truth for verified product specifications and claims."""
    product_id: str
    name: str
    category: ProductCategory
    base_price_vnd: float
    price_vnd: float
    discount_percent: int
    stock: Optional[int] = None
    verified_features: List[str] = field(default_factory=list)
    allowed_claims: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class PersonaRef:
    """MC/Host persona reference descriptor."""
    persona_id: str
    name: str
    descriptor: str


@dataclass(frozen=True)
class CameraSpec:
    """Camera planning specification with narrative purpose."""
    shot_size: str      # WIDE / MEDIUM / CLOSEUP / MACRO
    movement: str       # STATIC / GIMBAL_PAN / SLOW_PUSH_IN / HANDHELD
    purpose: str        # Narrative purpose (mandatory)


@dataclass(frozen=True)
class ContinuityConstraints:
    """Constraints ensuring visual continuity across shots."""
    character_lock: Optional[str] = None
    product_lock: Optional[str] = None
    environment_lock: str = "STUDIO_LIGHTING_ENV"


@dataclass(frozen=True)
class Shot:
    """Structured shot model for video generation and live-selling."""
    shot_id: str
    segment_type: str                  # HOOK, BODY_CLOSEUP, BODY_MODEL, CTA
    dialogue: str
    dialogue_variants: List[str]
    duration_budget_s: float           # Computed by TimingEngine
    camera: CameraSpec
    asset_ref: Optional[str] = None    # Resolved through AssetRegistry
    persona: Optional[PersonaRef] = None
    product: Optional[ProductFacts] = None
    continuity: ContinuityConstraints = field(default_factory=ContinuityConstraints)
    negative_constraints: List[str] = field(default_factory=lambda: ["NO on-screen text", "NO subtitles", "NO watermarks", "NO price tags", "NO logos"])


@dataclass(frozen=True)
class CompiledPrompt:
    """Model-agnostic compiled prompt with duration synchronization."""
    shot_id: str
    model_target: str                  # "veo3" | "kling" | "runway"
    sections: Dict[str, str]           # {"IDENTITY":..., "PRODUCT":..., "ACTION":..., "CAMERA":..., "NEGATIVE":...}
    final_text: str                    # Versioned, deterministic render
    duration_s: float                  # Synchronized with Shot.duration_budget_s
