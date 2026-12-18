"""GCP Cloud Run integration for Data Center Commander.

The ONE component in ``dcc.autoscaling`` that talks to a real cloud API.
``CloudRunAdapter`` issues live, bounded HTTP ``GET`` requests to
``run.googleapis.com/v2`` against a real project, so results reflect actual
service state. Every request is a read: it cannot create, update or delete a
service, and therefore cannot change capacity.

Note that only instance counts are real data. Request/latency/CPU/memory fields
are placeholder zeros, and ``get_scaling_recommendation`` echoes its own computed
values back as ``current_*`` — see ``docs/autoscaling-scope.md``.
"""
from __future__ import annotations

from .adapter import (
    CloudRunAdapter,
    CloudRunAuthError,
    CloudRunError,
    CloudRunNotFoundError,
    CloudRunValidationError,
    get_adapter,
)
from .models import (
    CloudRunCPUAllocation,
    CloudRunDeployment,
    CloudRunIngress,
    CloudRunMetrics,
    CloudRunScalingRecommendation,
    CloudRunServiceConfig,
    CloudRunServiceStatus,
    CloudRunStatus,
)

__all__ = [
    "CloudRunAdapter",
    "CloudRunAuthError",
    "CloudRunCPUAllocation",
    "CloudRunDeployment",
    "CloudRunError",
    "CloudRunIngress",
    "CloudRunMetrics",
    "CloudRunNotFoundError",
    "CloudRunScalingRecommendation",
    "CloudRunServiceConfig",
    "CloudRunServiceStatus",
    "CloudRunStatus",
    "CloudRunValidationError",
    "get_adapter",
]

__version__ = "0.1.0"
