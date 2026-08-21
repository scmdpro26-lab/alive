"""
Asset Resolver for Live-Commerce B-roll and Video Binding.
Prevents cross-category asset corruption (e.g. polo shirt video on kitchen appliances) and dynamically binds valid video assets.
"""

from dataclasses import dataclass
from typing import Optional, Dict
import logging
from autolive.domain.models.shot import ProductCategory

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ResolvedAsset:
    """Resolved B-roll video asset metadata."""
    asset_id: str
    video_file_name: Optional[str]
    video_url: Optional[str]
    broll_layout: str  # NONE, FULL_SCREEN, PIP_CORNER
    is_auto_trimmed: bool
    is_fallback: bool = False


# Known asset registry mapping category & segment_type to authentic available assets
CATEGORY_ASSET_REGISTRY: Dict[str, Dict[str, Dict[str, str]]] = {
    ProductCategory.FASHION.value: {
        "BODY_CLOSEUP": {
            "video_file_name": "polo_fabric_closeup.mp4",
            "video_url": "/assets/videos/polo_fabric_closeup.mp4",
            "broll_layout": "FULL_SCREEN",
        },
        "BODY_MODEL": {
            "video_file_name": "polo_tryon_model.mp4",
            "video_url": "/assets/videos/polo_tryon_model.mp4",
            "broll_layout": "PIP_CORNER",
        },
    },
    # Future category assets can be registered here when available
}


class AssetResolver:
    """
    Resolves verified video assets for a product category and segment type.
    Ensures zero silent cross-contamination of unrelated video assets.
    """

    @classmethod
    def resolve(
        cls,
        category: ProductCategory,
        segment_type: str,
        custom_video_file: Optional[str] = None,
        custom_video_url: Optional[str] = None,
    ) -> ResolvedAsset:
        """
        Resolves asset strictly respecting product category boundaries.
        """
        # If user explicitly provided a custom video upload for this segment
        if custom_video_file and custom_video_url:
            layout = "FULL_SCREEN" if segment_type == "BODY_CLOSEUP" else "PIP_CORNER" if segment_type == "BODY_MODEL" else "NONE"
            return ResolvedAsset(
                asset_id=f"custom_{segment_type.lower()}",
                video_file_name=custom_video_file,
                video_url=custom_video_url,
                broll_layout=layout,
                is_auto_trimmed=True,
            )

        cat_str = category.value if isinstance(category, ProductCategory) else str(category).lower()
        cat_assets = CATEGORY_ASSET_REGISTRY.get(cat_str)

        if cat_assets and segment_type in cat_assets:
            info = cat_assets[segment_type]
            return ResolvedAsset(
                asset_id=f"{cat_str}_{segment_type.lower()}",
                video_file_name=info["video_file_name"],
                video_url=info["video_url"],
                broll_layout=info["broll_layout"],
                is_auto_trimmed=True,
            )

        # For categories without authentic pre-packaged video assets,
        # explicitly return None instead of silently binding inappropriate video assets (e.g. polo on appliances)
        logger.debug(
            f"AssetResolver: No pre-packaged video asset for category '{cat_str}' segment '{segment_type}'. Setting video to None."
        )
        return ResolvedAsset(
            asset_id="none",
            video_file_name=None,
            video_url=None,
            broll_layout="NONE",
            is_auto_trimmed=False,
        )
