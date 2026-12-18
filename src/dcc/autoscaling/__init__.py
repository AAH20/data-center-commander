"""Autoscaling integrations for Data Center Commander.

CAPABILITY NOTICE — READ BEFORE USE
-----------------------------------
This package is a SIMULATOR for the AWS and Kubernetes surfaces. It computes
what a cluster *would* do and cannot change capacity anywhere.

  * ``dcc.autoscaling.aws`` (ASG, launch templates, scaling policies, lifecycle
    hooks, warm pools) stores everything in local dicts. It imports no AWS SDK
    and makes no AWS API call. ``ASGManager.set_desired_capacity`` resizes a
    Python object, not an Auto Scaling Group.
  * ``dcc.autoscaling.kubernetes`` and ``dcc.autoscaling.kubernetes_vpa`` apply
    the same arithmetic to dataclasses passed in by the caller. No cluster is
    contacted; ``HPAEngine.record_scaling_decision`` records a decision, it does
    not scale anything.
  * ``dcc.autoscaling.cloud_run.CloudRunAdapter`` is the one exception: it issues
    real, bounded HTTP requests to the Cloud Run API, but every request is a
    ``GET`` and it cannot mutate a service.

Nothing in this package is wired into the product. It has no API route, CLI
command or UI surface; only the test suite imports it. Treat every result here
as decision support for a human, never as the state of a live environment.

See ``docs/autoscaling-scope.md`` for the evidence behind each claim above.
"""
from __future__ import annotations

from pkgutil import extend_path as _extend_path

__path__ = _extend_path(__path__, __name__)

from .aws.asg import ASGError, ASGManager, ASGNotFoundError, ASGValidationError
from .aws.engine import AutoScalingEngine
from .aws.launch_templates import (
    LaunchTemplateError,
    LaunchTemplateManager,
    LaunchTemplateNotFoundError,
    LaunchTemplateValidationError,
)
from .aws.lifecycle_hooks import (
    LifecycleHookError,
    LifecycleHookManager,
    LifecycleHookNotFoundError,
    LifecycleHookValidationError,
)
from .aws.models import (
    AutoScalingGroup,
    CapacityRebalanceStrategy,
    HealthStatus,
    Instance,
    InstanceReusePolicy,
    LaunchTemplate,
    LaunchTemplateSpecification,
    LifecycleHook,
    LifecycleState,
    LifecycleTransition,
    ScalingActivity,
    ScalingMetricType,
    ScalingPolicy,
    ScalingPolicyType,
    ScalingRecommendation,
    StepAdjustment,
    TerminationPolicy,
    WarmPool,
    WarmPoolState,
)
from .aws.scaling_policies import (
    ScalingPolicyError,
    ScalingPolicyManager,
    ScalingPolicyNotFoundError,
    ScalingPolicyValidationError,
)
from .aws.warm_pools import (
    WarmPoolError,
    WarmPoolManager,
    WarmPoolNotFoundError,
    WarmPoolValidationError,
)
from .cloud_run import (
    CloudRunAdapter,
    CloudRunCPUAllocation,
    CloudRunDeployment,
    CloudRunError,
    CloudRunIngress,
    CloudRunMetrics,
    CloudRunScalingRecommendation,
    CloudRunServiceConfig,
    CloudRunServiceStatus,
    CloudRunStatus,
    get_adapter,
)
from .kubernetes import (
    AutoscalingEngine,
    HPAConfiguration,
    HPAEngine,
    HPATarget,
    HPATargetKind,
    MetricSource,
    MetricsCollector,
    ScalingDirection,
    ScalingEvent,
    ScalingMetric,
    ScalingMetricType,
    ScalingPolicy,
    ScalingPolicyConfig,
    ScalingRecommendation,
    ScalingStatus,
)
from .kubernetes_vpa import (
    ContainerScalingMode,
    ContainerUsageSample,
    CrossVersionObjectReference,
    PodResourcePolicy,
    PodUsageRecord,
    RecommendedContainerResources,
    RecommendationState,
    ResourceName,
    ResourcePolicy,
    RolloutConfig,
    RolloutPhase,
    RolloutState,
    RolloutStrategy,
    ScalingDecision,
    TargetRef,
    TargetRefKind,
    UpdateMode,
    UpdatePolicyConfig,
    UpdatePolicyEngine,
    VPACondition,
    VPAEngine,
    VPAObject,
    VPARecommendation,
    VPARecommendationEngine,
    VPAReport,
    VPAMetricsSummary,
)

__all__ = [
    "ASGError",
    "ASGManager",
    "ASGNotFoundError",
    "ASGValidationError",
    "AutoScalingEngine",
    "AutoScalingGroup",
    "CapacityRebalanceStrategy",
    "HealthStatus",
    "Instance",
    "InstanceReusePolicy",
    "LaunchTemplate",
    "LaunchTemplateError",
    "LaunchTemplateManager",
    "LaunchTemplateNotFoundError",
    "LaunchTemplateSpecification",
    "LaunchTemplateValidationError",
    "LifecycleHook",
    "LifecycleHookError",
    "LifecycleHookManager",
    "LifecycleHookNotFoundError",
    "LifecycleHookValidationError",
    "LifecycleState",
    "LifecycleTransition",
    "ScalingActivity",
    "ScalingMetricType",
    "ScalingPolicy",
    "ScalingPolicyError",
    "ScalingPolicyManager",
    "ScalingPolicyNotFoundError",
    "ScalingPolicyType",
    "ScalingPolicyValidationError",
    "ScalingRecommendation",
    "StepAdjustment",
    "TerminationPolicy",
    "WarmPool",
    "WarmPoolError",
    "WarmPoolManager",
    "WarmPoolNotFoundError",
    "WarmPoolState",
    "WarmPoolValidationError",
    "CloudRunAdapter",
    "CloudRunCPUAllocation",
    "CloudRunDeployment",
    "CloudRunError",
    "CloudRunIngress",
    "CloudRunMetrics",
    "CloudRunScalingRecommendation",
    "CloudRunServiceConfig",
    "CloudRunServiceStatus",
    "CloudRunStatus",
    "get_adapter",
    "AutoscalingEngine",
    "HPAConfiguration",
    "HPAEngine",
    "HPATarget",
    "HPATargetKind",
    "MetricSource",
    "MetricsCollector",
    "ScalingDirection",
    "ScalingEvent",
    "ScalingMetric",
    "ScalingMetricType",
    "ScalingPolicy",
    "ScalingPolicyConfig",
    "ScalingRecommendation",
    "ScalingStatus",
    "ContainerScalingMode",
    "ContainerUsageSample",
    "CrossVersionObjectReference",
    "PodResourcePolicy",
    "PodUsageRecord",
    "RecommendedContainerResources",
    "RecommendationState",
    "ResourceName",
    "ResourcePolicy",
    "RolloutConfig",
    "RolloutPhase",
    "RolloutState",
    "RolloutStrategy",
    "ScalingDecision",
    "TargetRef",
    "TargetRefKind",
    "UpdateMode",
    "UpdatePolicyConfig",
    "UpdatePolicyEngine",
    "VPACondition",
    "VPAEngine",
    "VPAObject",
    "VPARecommendation",
    "VPARecommendationEngine",
    "VPAReport",
    "VPAMetricsSummary",
]
