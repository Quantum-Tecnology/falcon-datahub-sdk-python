"""SDK Python do Falcon DataHub — dados públicos do Brasil.

    from falcon_datahub import FalconDataHub

    dh = FalconDataHub(token="fdx_...")
    print(dh.vehicle.search("ABC1D23").data)
"""
from __future__ import annotations

from .client import FalconDataHub
from .config import DEFAULT_BASE_URL, FalconConfig
from .exceptions import (
    AuthError,
    FalconError,
    ForbiddenError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    TimeoutError_,
    ValidationError,
)
from .response import ApiResponse

__version__ = "0.1.0"

__all__ = [
    "FalconDataHub",
    "FalconConfig",
    "DEFAULT_BASE_URL",
    "ApiResponse",
    "FalconError",
    "AuthError",
    "ForbiddenError",
    "NotFoundError",
    "ValidationError",
    "QuotaExceededError",
    "RateLimitError",
    "ServerError",
    "TimeoutError_",
    "__version__",
]
