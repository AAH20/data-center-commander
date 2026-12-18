"""Kubernetes Vertical Pod Autoscaler (VPA) integration — SIMULATION ONLY.

Provides VPA recommendation analysis, update policy management, and
scaling decision generation for Kubernetes workloads.

No Kubernetes client is imported and no API server is contacted. VPA objects,
usage samples and pod records are dataclasses the caller constructs; this module
computes recommended resource requests from them and cannot resize a container,
evict a pod or change a VPA's update mode.

Features:
  - VPA recommendation parsing and analysis
  - Update policy evaluation (Off, Initial, Auto, Recreate)
  - Rollout strategy management (Canary, Blue/Green, Rolling)
  - Resource policy constraints (min/max per container)
  - Metrics summary computation (avg, p95, p99)
  - Scaling decision generation with confidence scoring
"""
from __future__ import annotations

from .engine import VPAEngine
from .models import (
    ContainerScalingMode,
    ContainerUsageSample,
    CrossVersionObjectReference,
    PodResourcePolicy,
    PodUsageRecord,
    RecommendedContainerResources,
    RecommendationState,
    ResourceName,
    ResourcePolicy,
    ScalingDecision,
    TargetRef,
    TargetRefKind,
    UpdateMode,
    VPACondition,
    VPAObject,
    VPARecommendation,
    VPAReport,
    VPAMetricsSummary,
)
from .recommendations import VPARecommendationEngine
from .update_policies import (
    RolloutConfig,
    RolloutPhase,
    RolloutState,
    RolloutStrategy,
    UpdatePolicyConfig,
    UpdatePolicyEngine,
)

__all__ = [
    # Engine
    "VPAEngine",
    # Models
    "ContainerScalingMode",
    "ContainerUsageSample",
    "CrossVersionObjectReference",
    "PodResourcePolicy",
    "PodUsageRecord",
    "RecommendedContainerResources",
    "RecommendationState",
    "ResourceName",
    "ResourcePolicy",
    "ScalingDecision",
    "TargetRef",
    "TargetRefKind",
    "UpdateMode",
    "VPACondition",
    "VPAObject",
    "VPARecommendation",
    "VPAReport",
    "VPAMetricsSummary",
    # Recommendations
    "VPARecommendationEngine",
    # Update Policies
    "RolloutConfig",
    "RolloutPhase",
    "RolloutState",
    "RolloutStrategy",
    "UpdatePolicyConfig",
    "UpdatePolicyEngine",
]

__version__ = "0.1.0"
