"""Data Center Commander — Kubernetes Autoscaling Engine (SIMULATION).

Provides horizontal pod autoscaler (HPA) management, custom metrics,
external metrics, scaling recommendations, and cost optimization modelled
for Kubernetes workloads.

SIMULATION ONLY: no Kubernetes client is imported, no kubeconfig is read and no
API server is contacted. "Cluster" and "namespace" here are plain strings used
as identifiers for in-memory objects; they do not address a live cluster. Cost
figures are flat placeholder rates ($50/replica/month), not billing data.
"""

from .engine import AutoscalingEngine
from .hpa import HPAEngine
from .metrics import MetricsCollector
from .models import (
    AutoscalingReport,
    HPAConfiguration,
    HPATarget,
    HPATargetKind,
    MetricSource,
    ScalingDirection,
    ScalingEvent,
    ScalingMetric,
    ScalingMetricType,
    ScalingPolicy,
    ScalingPolicyConfig,
    ScalingRecommendation,
    ScalingStatus,
)

__all__ = [
    # Enums
    "HPATargetKind",
    "MetricSource",
    "ScalingDirection",
    "ScalingMetricType",
    "ScalingPolicy",
    "ScalingStatus",
    # Models
    "AutoscalingReport",
    "HPAConfiguration",
    "HPATarget",
    "ScalingEvent",
    "ScalingMetric",
    "ScalingPolicyConfig",
    "ScalingRecommendation",
    # Engines
    "AutoscalingEngine",
    "HPAEngine",
    "MetricsCollector",
]

__version__ = "0.1.0"
