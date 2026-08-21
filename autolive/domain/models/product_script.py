"""
Product Script & Objection Handling Knowledge Base.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass(frozen=True)
class ObjectionHandling:
    keyword: str
    objection_type: str   # e.g., "PRICE_TOO_HIGH", "SIZE_QUESTION", "MATERIAL_QUALITY"
    script_response: str


@dataclass(frozen=True)
class ProductScript:
    """Structured 4-Phase Live Pitch Script + Dynamic Objection Handling."""
    hook_script: str
    feature_script: str
    tryon_script: str
    fomo_cta_script: str
    key_selling_points: List[str] = field(default_factory=list)
    objection_handlings: List[ObjectionHandling] = field(default_factory=list)

    def get_segment_script(self, segment_index: int) -> str:
        """Resolve pitch script for segment index (1..4)."""
        if segment_index == 1:
            return self.hook_script
        elif segment_index == 2:
            return self.feature_script
        elif segment_index == 3:
            return self.tryon_script
        elif segment_index == 4:
            return self.fomo_cta_script
        return self.hook_script

    def find_objection_response(self, text: str) -> Optional[str]:
        """Match comment text against known product objection handlers."""
        lower = text.lower()
        for obj in self.objection_handlings:
            if obj.keyword.lower() in lower:
                return obj.script_response
        return None
