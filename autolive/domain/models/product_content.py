"""
Product Media Content & Visual Assets for Live Broadcasting.
"""

from dataclasses import dataclass
from typing import Optional, List


@dataclass(frozen=True)
class ProductContent:
    """Media assets bound to a product for multi-segment video presentation."""
    hook_video_url: Optional[str] = None
    broll_video_url: Optional[str] = None
    tryon_video_url: Optional[str] = None
    cta_video_url: Optional[str] = None
    thumbnail_url: str = ""
    aspect_ratio: str = "9:16"
    extra_gallery_urls: List[str] = None

    def get_segment_video_url(self, segment_index: int) -> Optional[str]:
        """Resolve appropriate video URL for segment index (1..4)."""
        if segment_index == 1:
            return self.hook_video_url or self.broll_video_url
        elif segment_index == 2:
            return self.broll_video_url or self.hook_video_url
        elif segment_index == 3:
            return self.tryon_video_url or self.broll_video_url
        elif segment_index == 4:
            return self.cta_video_url or self.broll_video_url
        return self.broll_video_url
