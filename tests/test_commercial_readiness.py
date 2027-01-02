"""Commercial readiness evaluation — gates, benchmarks, evolution."""
from __future__ import annotations

import pytest

from dcc.commercial.readiness import (
    AUDIT_ACCEPT_RATE,
    AUDIT_TO_PLATFORM_RATE,
    DEFAULT_BASELINE,
    EVOLUTION_BOUNDS,
    GATES,
    GATE_BY_ID,
    OfferMix,
    conversations_per_contract,
    evaluate,
    evolve_offer,
    expected_value_per_conversation,
    nearest_rank,
    score_gate,
    summarize_latency,
)


def test_weights_sum_to_100_and_ids_are_unique():
    assert sum(g.weight for g in GATES) == 100
    assert len({g.id for g in GATES}) == len(GATES)


def test_pass_partial_fail_scores():
    gate = GATE_BY_ID["live_aws_deployment"]  # weight 20
    assert score_gate(gate, "pass", "").score == 20
    assert score_gate(gate, "partial", "").score == 10
    assert score_gate(gate, "fail", "").score == 0
    with pytest.raises(ValueError):
        score_gate(gate, "maybe", "")


def test_evaluate_flags_missing_and_verdict():
    results = [score_gate(g, "pass", "ok") for g in GATES if g.id != "decision_memo"]
    rep = evaluate(results)
    assert rep["missing_gates"] == ["decision_memo"]
    assert rep["score"] == 90
    assert rep["max_score"] == 90
    assert rep["percent"] == 100.0
    assert rep["verdict"] == "ready_to_quote"


def test_evaluate_low_score_is_not_ready():
    results = [score_gate(g, "fail", "absent") for g in GATES]
    rep = evaluate(results)
    assert rep["score"] == 0
    assert rep["verdict"] == "not_ready"


def test_evaluate_rejects_unknown_gate():
    gate = GATES[0]
    bad = score_gate(gate, "pass", "ok")
    bad.id = "not_a_gate"
    with pytest.raises(ValueError):
        evaluate([bad])


def test_nearest_rank():
    xs = [10.0, 20.0, 30.0, 40.0]
    assert nearest_rank(xs, 0.50) == 20.0   # ceil(2) - 1 = 1
    assert nearest_rank(xs, 0.95) == 40.0   # ceil(3.8) - 1 = 3
    assert nearest_rank(xs, 1.0) == 40.0
    with pytest.raises(ValueError):
        nearest_rank([], 0.5)
    with pytest.raises(ValueError):
        nearest_rank(xs, 0)


def test_summarize_latency_shape():
    s = summarize_latency([5, 1, 3, 2, 4])
    assert s["n"] == 5
    assert s["min_ms"] == 1.0
    assert s["max_ms"] == 5.0
    assert s["p50_ms"] == 3.0
    assert s["p95_ms"] == 5.0


def test_default_baseline_is_the_300k_contract():
    assert DEFAULT_BASELINE.contract_value == 300_000
    assert DEFAULT_BASELINE.platform_annual + DEFAULT_BASELINE.onboarding + DEFAULT_BASELINE.module == 300_000


def test_conversations_per_contract_at_reference():
    # At the reference price there is no decay: 0.25 * 0.50 = 0.125 -> 8 conversations.
    assert conversations_per_contract(DEFAULT_BASELINE) == pytest.approx(
        1.0 / (AUDIT_ACCEPT_RATE * AUDIT_TO_PLATFORM_RATE)
    )
    assert conversations_per_contract(DEFAULT_BASELINE) == pytest.approx(8.0)


def test_expected_value_prefers_audit_fee_all_else_equal():
    a = OfferMix(150_000, 80_000, 70_000, audit_fee=10_000)
    b = OfferMix(150_000, 80_000, 70_000, audit_fee=30_000)
    assert expected_value_per_conversation(b) > expected_value_per_conversation(a)


def test_conversion_decays_above_reference():
    at_ref = OfferMix(180_000, 80_000, 40_000, 20_000)   # 300k
    above = OfferMix(220_000, 100_000, 60_000, 20_000)  # 380k
    # contracts per conversion must be higher (worse) above the reference price
    assert conversations_per_contract(above) > conversations_per_contract(at_ref)


def test_evolve_offer_respects_bounds_and_never_regresses():
    result = evolve_offer(DEFAULT_BASELINE, generations=6)
    assert result["illustrative"] is True
    trace = result["generations"]
    assert len(trace) == 7  # generation 0 + 6
    objectives = [row["objective_usd"] for row in trace]
    assert objectives == sorted(objectives)
    assert result["lift_percent"] >= 0

    bounds = {name: (lo, hi) for name, lo, hi, _ in EVOLUTION_BOUNDS}
    best = result["best"]["mix"]
    for name, (lo, hi) in bounds.items():
        assert lo <= best[name] <= hi, (name, best[name])

    # the search may not leave the contract at a value below the reference
    assert result["best"]["mix"]["contract_value"] >= 300_000


def test_evolve_offer_rejects_zero_generations():
    with pytest.raises(ValueError):
        evolve_offer(DEFAULT_BASELINE, generations=0)


def test_evolve_is_deterministic():
    a = evolve_offer(DEFAULT_BASELINE, generations=4)
    b = evolve_offer(DEFAULT_BASELINE, generations=4)
    assert a["best"] == b["best"]
    assert a["generations"] == b["generations"]
