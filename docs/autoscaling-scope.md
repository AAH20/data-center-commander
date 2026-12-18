# `dcc.autoscaling` — scope and honest capability statement

**Status: SIMULATOR. This package cannot change capacity in any environment.**
No part of it can start, stop, resize, scale or terminate a real instance, pod,
service or autoscaling group.

Read this before pointing `dcc.autoscaling` at a production account, because the
class and method names (`ASGManager.create`, `set_desired_capacity`,
`HPAEngine.*`) read exactly like the cloud APIs they are modelled on.

## What is actually in the package

Four independent surfaces, three of which are pure in-memory simulations and one
of which is a real but strictly read-only API client.

| Surface | Backing state | Talks to a cloud API? | Can change capacity? |
|---|---|---|---|
| `aws` (ASG, launch templates, scaling policies, lifecycle hooks, warm pools) | local `dict` in the manager object | **No** | **No** |
| `kubernetes` (HPA, metrics, recommendations) | local `dict` in the engine object | **No** | **No** |
| `kubernetes_vpa` (VPA recommendations, update policies) | local dataclasses passed in by the caller | **No** | **No** |
| `cloud_run` (`CloudRunAdapter`) | live HTTP `GET` to `run.googleapis.com` | **Yes — GET only** | **No** |

## Evidence for the AWS and Kubernetes claims

`ASGManager` stores every group it is told about in a plain dict:

```python
# src/dcc/autoscaling/aws/asg.py:56
self._asgs: dict[str, AutoScalingGroup] = {}
```

`create`, `update`, `delete`, `set_desired_capacity`, `suspend_processes`,
`attach_instance` and `detach_instance` only read and write that dict. There is
no `boto3`, `botocore` or any other AWS SDK anywhere in the package:

```
$ grep -rnE 'boto3|botocore|aws-sdk' --include='*.py' src/dcc/autoscaling/
(no output)
```

The Kubernetes HPA engine behaves identically. Its most actuator-looking method
mutates a dataclass field in memory and then labels itself as done:

```python
# src/dcc/autoscaling/kubernetes/hpa.py (record_scaling_decision)
hpa.target.current_replicas = new_replicas
hpa.status = ScalingStatus.SCALING
```

That `ScalingStatus.SCALING` is a bookkeeping value on a local object. Nothing
observes it, nothing advances it to a terminal state, and no cluster is
contacted.

### Proof: the simulation still "works" with the network unplugged

Run this from the repo root. It disables outbound connections, then drives both
surfaces through the operations their names suggest actually do something:

```
$ PYTHONPATH=src .venv/bin/python - <<'PY'
import socket
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(OSError("NETWORK BLOCKED BY PROBE"))

from dcc.autoscaling import AutoScalingEngine
from dcc.autoscaling.kubernetes import HPAEngine, HPATarget, HPATargetKind

eng = AutoScalingEngine()
print("asgs known at start:", len(eng.asgs.list_asgs()))
_, asg = eng.create_asg_with_template(name="prod-web", min_size=2, max_size=10,
                                     desired_capacity=4, image_id="ami-12345678",
                                     instance_type="m5.large")
print("desired_capacity after create:", asg.desired_capacity)
eng.asgs.set_desired_capacity(asg.asg_id, 9)
print("desired_capacity after set_desired_capacity(9):", asg.desired_capacity)

h = HPAEngine()
tgt = HPATarget(cluster="prod-us-east", namespace="payments", name="api",
                kind=HPATargetKind.DEPLOYMENT, current_replicas=3,
                min_replicas=1, max_replicas=20)
h.create_hpa(tgt)
ev = h.record_scaling_decision("prod-us-east", "payments", "api", 8)
print("record_scaling_decision ->", ev.to_replicas, "replicas; target now:", tgt.current_replicas)
PY
asgs known at start: 0
desired_capacity after create: 4
desired_capacity after set_desired_capacity(9): 9
record_scaling_decision -> 8 replicas; target now: 8
```

Every "mutation" succeeded with outbound connections disabled. Neither surface
noticed, because neither opens a socket.

The Cloud Run adapter, by contrast, fails the moment the network is unavailable.
Auth is stubbed here so the call gets *past* credentials and actually attempts
egress:

```
$ PYTHONPATH=src .venv/bin/python - <<'PY'
import socket
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(OSError("NETWORK BLOCKED BY PROBE"))
import dcc.autoscaling.cloud_run.adapter as ad
ad._get_access_token = lambda: "fake-token-for-probe"
try:
    ad.CloudRunAdapter(project_id="demo-project").get_service("my-svc", "us-central1")
except Exception as exc:
    print(f"{type(exc).__name__}: {exc}")
print(ad.CloudRunAdapter(project_id="demo-project")._api_url("us-central1/services/my-svc"))
PY
CloudRunError: Cloud Run API unavailable (URLError)
https://run.googleapis.com/v2/projects/demo-project/locations/us-central1/services/my-svc
```

So the split is clean: AWS and Kubernetes never reach the network, Cloud Run
does and fails there when it cannot.

## The Cloud Run exception, stated precisely

`CloudRunAdapter` is *not* a simulator. It takes real identifiers
(`GOOGLE_CLOUD_PROJECT`, region, service name), authenticates, and issues real
requests to `https://run.googleapis.com/v2` (`cloud_run/adapter.py:43`). Every
request it makes is built with `method="GET"` — both the API fetch
(`_get_json`, line 88) and the metadata-server token fetch (line 126) — and
redirects are disabled to prevent SSRF (`_NoRedirect`, line 72). It is a genuine
read path: `list_services()`, `get_service()`, `health_check()`.

It still cannot change capacity, because it never issues a write. That is a
property of the code, not of credentials or configuration.

Two limitations mean its *derived* numbers should not be trusted as data:

- `get_metrics()` returns placeholder zeros for `request_count`,
  `request_latency_ms`, `average_concurrency`, `error_count`,
  `cpu_utilization` and `memory_utilization` — the source comments say "Would
  come from monitoring API". For instance counts, `active_instances` and
  `desired_instances` are read from the response's `status.instanceSplit` field;
  if the API response does not contain that field, both silently default to 0,
  so a zero here means "not reported" as easily as it means "no instances".
- `get_scaling_recommendation()` sets `current_min_instances` /
  `current_max_instances` to the *computed recommendation*, not to the service's
  actual configured values. So `current_*` in that result are not observed
  state, and `recommended_*` equals them by construction. The recommendation is
  currently a restatement of itself and carries no independent signal.

## Consumers

Nothing outside the package imports it except two test modules:

```
$ grep -rn 'autoscaling' --include='*.py' src/ ui/ scripts/ | grep -v '^src/dcc/autoscaling/'
(no output)
```

Only `tests/test_cloud_run.py` and `tests/test_kubernetes_vpa.py` import from
`dcc.autoscaling`. There is no API route, CLI command, scheduler or UI surface
that calls it. It is not wired into the product.

Consequently the package is **decision-support scaffolding with no consumer**.
It is not an orphan scheduled for deletion because its logic is the reference
implementation of the scaling arithmetic the product would need, and because
`docs/orphan-package-audit.md` records it as one of four such packages — removal
is an architectural decision for the orchestrator, not a labelling one.

## What the labels in the code now say

Every module and class a reader could plausibly mistake for an actuator carries
an explicit statement that it computes on in-memory state and calls no cloud
API. The previous sentence in six AWS modules — *"All operations are advisory
and read-only against the AWS API unless explicitly permitted"* — was removed:
it implied an AWS API connection existed and was merely being held read-only.
No such connection exists.

`HPAEngine.apply_scaling` was renamed to `HPAEngine.record_scaling_decision`.
The old name asserted a side effect the method does not have. The rename was
safe: the old name had zero callers in the repository (outside its own
definition) and no test referenced it.

## If you want this to actuate

That is a deliberate, separate change, and it should not be made by relaxing
these labels. It would require a real SDK client, credentials handling, retry
and idempotency, an audit trail, and an explicit opt-in that is absent from the
product's current read-only posture.
