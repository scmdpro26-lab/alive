"""
Product Funnel Metrics & Conversion Telemetry.
Distinguishes between verified native platform metrics and in-stream derived telemetry.
"""

from dataclasses import dataclass
from typing import Dict, Any
from autolive.domain.models.enums import MetricSource


@dataclass(frozen=True)
class ProductMetrics:
    """
    Commerce & Telemetry Metrics for a single product during live broadcasting.
    Explicitly tags derived metrics to prevent misinterpreting estimated CTR as native API data.
    """
    impressions: int = 0
    pitch_duration_s: float = 0.0
    derived_clicks: int = 0
    derived_cart_opens: int = 0
    orders_created: int = 0
    orders_paid: int = 0
    revenue_vnd: int = 0
    metric_source: MetricSource = MetricSource.DERIVED
    confidence_score: float = 1.0

    @property
    def revenue(self) -> float:
        """Backward-compatible float accessor."""
        return float(self.revenue_vnd)

    @property
    def conversion_rate(self) -> float:
        """Confirmed paid conversion rate against impressions."""
        if self.impressions == 0:
            return 0.0
        return (self.orders_paid / self.impressions) * 100.0

    @property
    def derived_ctr(self) -> float:
        """Derived click-through rate percentage."""
        if self.impressions == 0:
            return 0.0
        return (self.derived_clicks / self.impressions) * 100.0

    @property
    def funnel_summary(self) -> Dict[str, Any]:
        """Structured funnel breakdown with explicit source metadata."""
        return {
            "impressions": self.impressions,
            "derived_clicks": self.derived_clicks,
            "derived_cart_opens": self.derived_cart_opens,
            "orders_created": self.orders_created,
            "orders_paid": self.orders_paid,
            "conversion_rate_pct": round(self.conversion_rate, 2),
            "derived_ctr_pct": round(self.derived_ctr, 2),
            "revenue_vnd": self.revenue_vnd,
            "source": self.metric_source.value,
            "confidence": self.confidence_score,
        }

    def with_impression(self, count: int = 1) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions + count,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks,
            derived_cart_opens=self.derived_cart_opens,
            orders_created=self.orders_created,
            orders_paid=self.orders_paid,
            revenue_vnd=self.revenue_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )

    def with_derived_click(self, count: int = 1) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks + count,
            derived_cart_opens=self.derived_cart_opens,
            orders_created=self.orders_created,
            orders_paid=self.orders_paid,
            revenue_vnd=self.revenue_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )

    def with_derived_cart_open(self, count: int = 1) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks,
            derived_cart_opens=self.derived_cart_opens + count,
            orders_created=self.orders_created,
            orders_paid=self.orders_paid,
            revenue_vnd=self.revenue_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )

    def with_order_created(self) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks,
            derived_cart_opens=self.derived_cart_opens,
            orders_created=self.orders_created + 1,
            orders_paid=self.orders_paid,
            revenue_vnd=self.revenue_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )

    def with_order_paid(self, amount_vnd: int) -> "ProductMetrics":
        return ProductMetrics(
            impressions=self.impressions,
            pitch_duration_s=self.pitch_duration_s,
            derived_clicks=self.derived_clicks,
            derived_cart_opens=self.derived_cart_opens,
            orders_created=self.orders_created,
            orders_paid=self.orders_paid + 1,
            revenue_vnd=self.revenue_vnd + amount_vnd,
            metric_source=self.metric_source,
            confidence_score=self.confidence_score,
        )
