"""
Multi-Dimensional Commercial Enums & Value Object Types for SCMD Auto Live v4.0.
"""

from enum import Enum


class ProductLifecycleState(str, Enum):
    """Lifecycle of a product within a live broadcasting campaign."""
    DRAFT = "DRAFT"             # Being created / edited, not ready for live
    READY = "READY"             # Configured with script and video, in live repository
    QUEUED = "QUEUED"           # Enqueued in the active live broadcast queue
    ACTIVE = "ACTIVE"           # Currently the primary active focus of pitch
    COMPLETED = "COMPLETED"     # Finished its pitch session in current live
    ARCHIVED = "ARCHIVED"       # Archived after live show


class ProductPinState(str, Enum):
    """Presentation / In-Stream Pinning State on Media Canvas & Live Bag."""
    UNPINNED = "UNPINNED"                 # Not pinned on stream
    PIN_REQUESTED = "PIN_REQUESTED"       # Pin request in-flight to platform / overlay
    PINNED = "PINNED"                     # Active pinned card visible to viewers
    UNPIN_REQUESTED = "UNPIN_REQUESTED"   # Unpin request in-flight


class ProductCommerceState(str, Enum):
    """Commercial pricing & promotional campaign state."""
    STANDARD_PRICE = "STANDARD_PRICE"             # Listed regular live price
    PROMOTION_SCHEDULED = "PROMOTION_SCHEDULED"   # Scheduled upcoming discount
    FLASH_SALE = "FLASH_SALE"                     # Time-limited urgency discount active
    CLEARANCE_DROP = "CLEARANCE_DROP"             # Clearance liquidation price


class ProductInventoryState(str, Enum):
    """Real-time inventory level categorization."""
    IN_STOCK = "IN_STOCK"         # Stock > 5 units
    LOW_STOCK = "LOW_STOCK"       # 1 <= Stock <= 5 units (FOMO trigger)
    SOLD_OUT = "SOLD_OUT"         # Stock == 0 units (Purchase lock)
    RESTOCKED = "RESTOCKED"       # Fresh inventory replenished


class OrderState(str, Enum):
    """Comprehensive Order Lifecycle States."""
    CREATED = "CREATED"           # Order initiated by user
    UNPAID = "UNPAID"             # Awaiting payment confirmation
    PAID = "PAID"                 # Payment confirmed (Triggers conversion & celebration)
    PACKED = "PACKED"             # Order packed in warehouse
    SHIPPED = "SHIPPED"           # Order handed to carrier
    COMPLETED = "COMPLETED"       # Delivered and finalized
    CANCELLED = "CANCELLED"       # Cancelled by buyer or system
    REFUNDED = "REFUNDED"         # Refunded after payment
    FAILED = "FAILED"             # Payment or checkout failure


class HighlightCapability(str, Enum):
    """Platform Pinning Capability Resolution."""
    SUPPORTED = "SUPPORTED"                           # Platform has direct native pin API
    UNSUPPORTED = "UNSUPPORTED"                       # Platform lacks pin API; SCMD handles via Overlay
    PENDING_OPERATOR_ACTION = "PENDING_OPERATOR_ACTION" # Requires manual click on Creator App
    FAILED = "FAILED"                                 # Operation failed with error


class MetricSource(str, Enum):
    """Source Classification for Telemetry & Analytics."""
    NATIVE = "NATIVE"           # Verified directly from platform API
    WEBHOOK = "WEBHOOK"         # Pushed from platform webhook
    DERIVED = "DERIVED"         # Computed logically from in-stream viewer signals
    SIMULATED = "SIMULATED"     # Generated from test simulation engine
