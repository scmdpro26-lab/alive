"""
Engines Package: ProductEngine, TimelineEngine, ShowEngine, VideoManager, CampaignGenerator.
"""

from autolive.engines.product_engine import ProductEngine
from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment
from autolive.engines.show_engine import ShowEngine
from autolive.engines.video_manager import VideoManager, VideoClip, BRollLayout
from autolive.engines.campaign_generator import CampaignGenerator, CampaignPlan, GeneratedSegment, HostPersona, CampaignTone

__all__ = [
    "ProductEngine",
    "TimelineEngine",
    "TimelineSegment",
    "ShowEngine",
    "VideoManager",
    "VideoClip",
    "BRollLayout",
    "CampaignGenerator",
    "CampaignPlan",
    "GeneratedSegment",
    "HostPersona",
    "CampaignTone",
]
