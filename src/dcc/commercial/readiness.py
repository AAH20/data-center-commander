"""Commercial readiness evaluation for the DCC enterprise (USD 300k) offer path.

Three layers, all deterministic given their inputs:

* **benchmarks** — timed probes against the live deployment.  These are the only
  measurements in the report; each carries the URL it was taken against.
* **evaluation** — weighted readiness gates.  A gate scores its weight only when
  the declared evidence is present; a gate whose evidence is absent scores zero.
  No gate is inferred from intent, a plan, or a prior run.
* **evolution** — the offer model.  Prices and conversion assumptions are
  parameters, not results, and are emitted with ``illustrative: true``.  The
  search hill-climbs the offer mix inside declared bounds and reports the
  generation trace that produced the best mix.

Nothing in this module performs I/O.  The CLI (``scripts/gtm_readiness.py``)
collects the measurements and evidence, then calls in here.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Sequence

READY_THRESHOLD = 80
CLOSE_THRESHOLD = 60

ILLUSTRATIVE_DISCLAIMER = (
    "Illustrative planning model — NOT verified customers, pricing or revenue. "
    "Prices and conversion rates are parameters declared by the operator."
)


# --------------------------------------------------------------------------- #
# Evaluation: weighted gates
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class GateSpec:
    """One readiness gate and the weight it contributes when it passes."""

    id: str
    title: str
    weight: int
    evidence: str


GATES: tuple[GateSpec, ...] = (
    GateSpec(
        "live_aws_deployment",
        "Product is live on AWS (ECS Fargate + RDS behind ALB)",
        20,
        "GET https://dcc.a2zsoc.com/healthz == 200 and /readyz ready=true",
    ),
    GateSpec(
        "demo_tenant_data",
        "Demo tenant is seeded (first screen shows data, not zero)",
        20,
        "GET /v2/overview?tenant_id=<demo> facility_count >= 1",
    ),
    GateSpec(
        "marketplace_listed",
        "AWS Marketplace product record exists",
        10,
        "docs/gtm/aws-marketplace-evidence.json product.id",
    ),
    GateSpec(
        "revenue_measurement",
        "Revenue measurement tag is visible to AWS",
        10,
        "docs/gtm/aws-marketplace-evidence.json revenue_measurement.tagged_resources >= 1",
    ),
    GateSpec(
        "architecture_details",
        "Architecture details submitted for the Deployed-on-AWS badge",
        10,
        "docs/gtm/aws-marketplace-evidence.json architecture_details.status",
    ),
    GateSpec(
        "security_pack",
        "Security / due-diligence pack written",
        10,
        "docs/SECURITY_PACK.md exists",
    ),
    GateSpec(
        "offer_pack",
        "Offer pack written (enterprise + campus audit)",
        10,
        "docs/offers/DCC-ENTERPRISE-OFFER.md and docs/offers/DCC-CAMPUS-DECISION-AUDIT.md exist",
    ),
    GateSpec(
        "decision_memo",
        "Decision memo artefact generated from the app",
        10,
        "artifacts/gtm/decision-memo.md exists",
    ),
)

GATE_BY_ID = {g.id: g for g in GATES}


@dataclass
class GateResult:
    """Outcome of one gate.

    ``status`` is one of ``pass`` (full weight), ``partial`` (half weight,
    rounded down) or ``fail`` (zero).  ``evidence`` is a short human-readable
    string quoting what was actually observed.
    """

    id: str
    title: str
    weight: int
    status: str
    score: int
    evidence: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "weight": self.weight,
            "status": self.status,
            "score": self.score,
            "evidence": self.evidence,
        }


def score_gate(gate: GateSpec, status: str, evidence: str) -> GateResult:
    """Build a GateResult, computing the score from the declared status."""
    if status not in ("pass", "partial", "fail"):
        raise ValueError(f"unknown gate status: {status!r}")
    if status == "pass":
        score = gate.weight
    elif status == "partial":
        score = gate.weight // 2
    else:
        score = 0
    return GateResult(gate.id, gate.title, gate.weight, status, score, evidence)


def evaluate(results: Sequence[GateResult]) -> dict[str, Any]:
    """Score a set of gate results against the fixed catalogue."""
    known = {g.id: g for g in GATES}
    seen = [r.id for r in results]
    missing = [g.id for g in GATES if g.id not in seen]
    unknown = [i for i in seen if i not in known]
    if unknown:
        raise ValueError(f"unknown gate ids: {unknown}")

    total_weight = sum(known[i].weight for i in seen)
    score = sum(r.score for r in results)
    max_score = sum(known[i].weight for i in seen)

    if score >= READY_THRESHOLD * max_score / 100:
        verdict = "ready_to_quote"
    elif score >= CLOSE_THRESHOLD * max_score / 100:
        verdict = "close"
    else:
        verdict = "not_ready"

    return {
        "score": score,
        "max_score": max_score,
        "percent": round(100.0 * score / max_score, 1) if max_score else 0.0,
        "verdict": verdict,
        "gates": [r.as_dict() for r in results],
        "missing_gates": missing,
        "weights_assigned": total_weight,
    }


# --------------------------------------------------------------------------- #
# Benchmarks: nearest-rank quantiles over measured samples
# --------------------------------------------------------------------------- #

def nearest_rank(values: Sequence[float], pct: float) -> float:
    """Nearest-rank quantile: idx = ceil(pct * n) - 1.

    Raises ``ValueError`` on an empty sequence so a missing measurement can
    never be reported as zero latency.
    """
    if not values:
        raise ValueError("no samples")
    if not 0.0 < pct <= 1.0:
        raise ValueError(f"pct must be in (0, 1], got {pct!r}")
    xs = sorted(values)
    idx = max(0, math.ceil(pct * len(xs)) - 1)
    return xs[idx]


def summarize_latency(samples_ms: Sequence[float]) -> dict[str, float]:
    """Summarise a latency sample set: n, min, p50, p95, max (all in ms)."""
    if not samples_ms:
        raise ValueError("no samples")
    xs = sorted(float(x) for x in samples_ms)
    return {
        "n": len(xs),
        "min_ms": round(xs[0], 2),
        "p50_ms": round(nearest_rank(xs, 0.50), 2),
        "p95_ms": round(nearest_rank(xs, 0.95), 2),
        "max_ms": round(xs[-1], 2),
    }


# --------------------------------------------------------------------------- #
# Evolution: the offer mix
# --------------------------------------------------------------------------- #

REFERENCE_VALUE = 300_000  # the target contract value the price is anchored to
PRICE_ELASTICITY = 0.5  # conversion decay above the reference, illustrative
AUDIT_ACCEPT_RATE = 0.25  # qualified conversation -> paid audit, illustrative
AUDIT_TO_PLATFORM_RATE = 0.50  # paid audit -> platform contract, illustrative

# (id, low, high, step) — the bounds the search may not leave.
EVOLUTION_BOUNDS: tuple[tuple[str, int, int, int], ...] = (
    ("platform_annual", 120_000, 240_000, 10_000),
    ("onboarding", 40_000, 120_000, 10_000),
    ("module", 20_000, 60_000, 10_000),
    ("audit_fee", 10_000, 30_000, 5_000),
)


@dataclass(frozen=True)
class OfferMix:
    """One point in the offer design space (all money in USD, year one)."""

    platform_annual: int
    onboarding: int
    module: int
    audit_fee: int

    @property
    def contract_value(self) -> int:
        return self.platform_annual + self.onboarding + self.module

    def as_dict(self) -> dict[str, int]:
        return {
            "platform_annual": self.platform_annual,
            "onboarding": self.onboarding,
            "module": self.module,
            "audit_fee": self.audit_fee,
            "contract_value": self.contract_value,
        }


def _convert_rate(contract_value: int) -> float:
    """Conversion rate after the audit, decaying above the reference price.

    Below or at the reference the rate is the base rate; above it the rate is
    multiplied by ``(reference / value) ** elasticity`` so raising price
    eventually loses more value than it gains.
    """
    if contract_value <= 0:
        raise ValueError("contract_value must be positive")
    decay = min(1.0, (REFERENCE_VALUE / contract_value) ** PRICE_ELASTICITY)
    return AUDIT_TO_PLATFORM_RATE * decay


def expected_value_per_conversation(mix: OfferMix) -> float:
    """Expected year-one value of one qualified conversation (illustrative)."""
    p_convert = _convert_rate(mix.contract_value)
    audit_value = AUDIT_ACCEPT_RATE * mix.audit_fee
    platform_value = AUDIT_ACCEPT_RATE * p_convert * mix.contract_value
    return audit_value + platform_value


def conversations_per_contract(mix: OfferMix) -> float:
    """Qualified conversations required per signed platform contract."""
    p_convert = _convert_rate(mix.contract_value)
    denom = AUDIT_ACCEPT_RATE * p_convert
    if denom <= 0:
        raise ValueError("conversion rate must be positive")
    return 1.0 / denom


def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def evolve_offer(
    baseline: OfferMix,
    generations: int = 8,
) -> dict[str, Any]:
    """Hill-climb the offer mix inside ``EVOLUTION_BOUNDS``.

    Each generation tries one step in either direction on every coordinate in
    the declared order and keeps a move only when it strictly improves the
    objective.  The trace records the objective after each generation so a
    regression is visible rather than hidden.
    """
    if generations < 1:
        raise ValueError("generations must be >= 1")

    current = baseline
    best_obj = expected_value_per_conversation(current)
    trace: list[dict[str, Any]] = [
        {
            "generation": 0,
            "objective_usd": round(best_obj, 2),
            "contract_value": current.contract_value,
            "mix": current.as_dict(),
            "improved": False,
        }
    ]

    for gen in range(1, generations + 1):
        improved = False
        values = {
            "platform_annual": current.platform_annual,
            "onboarding": current.onboarding,
            "module": current.module,
            "audit_fee": current.audit_fee,
        }
        for name, low, high, step in EVOLUTION_BOUNDS:
            for delta in (step, -step):
                candidate_val = _clamp(values[name] + delta, low, high)
                if candidate_val == values[name]:
                    continue
                trial_values = dict(values)
                trial_values[name] = candidate_val
                trial = OfferMix(**trial_values)
                obj = expected_value_per_conversation(trial)
                if obj > best_obj:
                    best_obj = obj
                    values = trial_values
                    current = trial
                    improved = True
        trace.append(
            {
                "generation": gen,
                "objective_usd": round(best_obj, 2),
                "contract_value": current.contract_value,
                "mix": current.as_dict(),
                "improved": improved,
            }
        )

    return {
        "illustrative": True,
        "disclaimer": ILLUSTRATIVE_DISCLAIMER,
        "assumptions": {
            "reference_value": REFERENCE_VALUE,
            "price_elasticity": PRICE_ELASTICITY,
            "audit_accept_rate": AUDIT_ACCEPT_RATE,
            "audit_to_platform_rate": AUDIT_TO_PLATFORM_RATE,
            "bounds": [
                {"param": n, "low": lo, "high": hi, "step": st}
                for n, lo, hi, st in EVOLUTION_BOUNDS
            ],
        },
        "baseline": {
            "mix": baseline.as_dict(),
            "objective_usd": round(expected_value_per_conversation(baseline), 2),
            "conversations_per_contract": round(conversations_per_contract(baseline), 2),
        },
        "best": {
            "mix": current.as_dict(),
            "objective_usd": round(best_obj, 2),
            "conversations_per_contract": round(conversations_per_contract(current), 2),
        },
        "lift_percent": round(
            100.0
            * (best_obj - expected_value_per_conversation(baseline))
            / expected_value_per_conversation(baseline),
            2,
        ),
        "generations": trace,
    }


DEFAULT_BASELINE = OfferMix(
    platform_annual=180_000, onboarding=80_000, module=40_000, audit_fee=20_000
)
