"""AWS Auto Scaling integration for Data Center Commander — SIMULATION ONLY.

Models Auto Scaling Groups, launch templates, policies, lifecycle hooks and warm
pools as Python objects. No AWS SDK is imported and no AWS API is called, so
nothing in this subpackage can change capacity in an AWS account.

The names mirror the AWS API closely enough to be mistaken for it. Read
``docs/autoscaling-scope.md`` before pointing anything here at a real account.
"""
from __future__ import annotations

from .asg import ASGError, ASGManager, ASGNotFoundError, ASGValidationError
from .engine import AutoScalingEngine
from .launch_templates import (
    LaunchTemplateError,
    LaunchTemplateManager,
    LaunchTemplateNotFoundError,
    LaunchTemplateValidationError,
)
from .lifecycle_hooks import (
    LifecycleHookError,
    LifecycleHookManager,
    LifecycleHookNotFoundError,
    LifecycleHookValidationError,
)
from .models import (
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
from .scaling_policies import (
    ScalingPolicyError,
    ScalingPolicyManager,
    ScalingPolicyNotFoundError,
    ScalingPolicyValidationError,
)
from .warm_pools import (
    WarmPoolError,
    WarmPoolManager,
    WarmPoolNotFoundError,
    WarmPoolValidationError,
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
]
