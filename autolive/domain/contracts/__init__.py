"""
Domain Contracts & Protocols.
"""

from autolive.domain.contracts.traceable import TraceContext, TraceableProtocol
from autolive.domain.contracts.precondition import PreconditionProtocol

__all__ = [
    "TraceContext",
    "TraceableProtocol",
    "PreconditionProtocol",
]
