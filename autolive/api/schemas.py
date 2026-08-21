"""
API Data Transfer Objects (DTO) and Request/Response Schemas.
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass
class ShowStateDTO:
    show_id: str
    live_status: str
    show_mode: str
    scene_name: str
    current_product_id: Optional[str]
    product_name: str
    price: float
    stock: int
    discount_percent: float
    mc_state: str
    current_mc_action_id: Optional[str]
    assistant_state: str
    current_audio_action_id: Optional[str]
    active_action_owners: Dict[str, str]


@dataclass
class ActionInspectorDTO:
    active_owners: Dict[str, str]
    resume_queue_counts: Dict[str, int]
    resume_queue_items: List[Dict[str, Any]]


@dataclass
class ManualOverrideRequest:
    action_type: str
    domain: str = "AUDIO"
    text: str = ""
    gesture: Optional[str] = None
    priority: int = 1
    operator_id: str = "operator_admin"


@dataclass
class ProductSwitchRequest:
    product_id: str


@dataclass
class EventInjectionRequest:
    event_type: str
    user_name: str = "Khách Hàng"
    text: str = ""
    gift_name: Optional[str] = None
    diamond_count: int = 1
    quantity: int = 1
    total_amount: float = 0.0
