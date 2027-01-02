"""Commercial readiness evaluator for the DCC enterprise offer path.

Collects the measurements (live probes, evidence files), scores the readiness
gates, runs the offer-mix evolution and writes:

* ``artifacts/gtm/readiness.json``  — the full report
* ``artifacts/gtm/readiness.md``    — the one-page readout
* ``artifacts/gtm/history.json``    — append-only run history (evolution)

Usage::

    python scripts/gtm_readiness.py --base-url https://dcc.a2zsoc.com

Exit code is 0 when the report was written.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dcc.commercial.readiness import (
    DEFAULT_BASELINE,
    GATES,
    ILLUSTRATIVE_DISCLAIMER,
    evaluate,
    evolve_offer,
    score_gate,
    summarize_latency,
)

REPO = Path(__file__).resolve().parent.parent
DEMO_TENANT = "dcc00000-0000-4000-8000-000000000001"  # database/demo_seed.sql
EVIDENCE = REPO / "docs" / "gtm" / "aws-marketplace-evidence.json"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def probe(url: str, api_key: str | None = None, timeout: float = 20.0) -> dict[str, Any]:
    """One timed GET.  Returns status, parsed json, body excerpt and ms."""
    headers = {"User-Agent": "dcc-gtm-readiness/1.0"}
    if api_key:
        headers["X-API-Key"] = api_key
    req = urllib.request.Request(url, headers=headers)
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            status = resp.status
    except urllib.error.HTTPError as exc:  # 4xx/5xx still carries a body
        body = exc.read()
        status = exc.code
    ms = (time.perf_counter() - start) * 1000.0
    try:
        parsed = json.loads(body.decode("utf-8"))
    except Exception:
        parsed = None
    return {"status": status, "json": parsed, "body": body[:400].decode("utf-8", "replace"), "ms": ms}


def _probe_samples(url: str, n: int, api_key: str | None = None) -> dict[str, Any]:
    samples = [probe(url, api_key) for _ in range(n)]
    last = samples[-1]
    return {
        "url": url,
        "status": last["status"],
        "json": last["json"],
        "latency": summarize_latency([s["ms"] for s in samples]),
    }


def _read_key(path: str | None) -> str | None:
    if not path:
        return None
    p = Path(path).expanduser()
    if not p.exists():
        return None
    return p.read_text().strip() or None


def _load_evidence() -> dict[str, Any]:
    if not EVIDENCE.exists():
        return {}
    try:
        return json.loads(EVIDENCE.read_text())
    except Exception:
        return {}


def _file_gate(path: Path, min_bytes: int) -> tuple[str, str]:
    if not path.exists():
        return "fail", f"missing: {path.relative_to(REPO)}"
    size = path.stat().st_size
    if size < min_bytes:
        return "partial", f"{path.relative_to(REPO)} exists but only {size} bytes (<{min_bytes})"
    return "pass", f"{path.relative_to(REPO)} ({size} bytes)"


def build_gate_results(
    health: dict[str, Any],
    ready: dict[str, Any],
    apex: dict[str, Any],
    demo: dict[str, Any],
    evidence: dict[str, Any],
) -> list:
    results = []

    # 1. live deployment
    h_ok = health.get("status") == 200
    r_ready = bool((ready.get("json") or {}).get("ready"))
    r_ok = ready.get("status") == 200 and r_ready
    if h_ok and r_ok:
        checks = (ready.get("json") or {}).get("checks", {})
        status = "pass"
        ev = (
            f"healthz=200 p50={health['latency']['p50_ms']}ms; readyz=200 ready=true "
            f"database={checks.get('database')} schema={checks.get('schema')} "
            f"tenant_rls_tables={checks.get('tenant_rls_tables')}"
        )
    elif h_ok:
        status, ev = "partial", f"healthz=200 but readyz status={ready.get('status')}"
    else:
        status, ev = "fail", f"healthz status={health.get('status')}"
    results.append(score_gate(GATES[0], status, ev))

    # 2. demo tenant
    d = demo.get("json") or {}
    if demo.get("status") == 200 and (d.get("facility_count") or 0) >= 1:
        status = "pass"
        ev = f"facility_count={d.get('facility_count')} source_status={d.get('source_status')} synthetic={d.get('synthetic')}"
    elif demo.get("status") == 200:
        status = "fail"
        ev = f"facility_count={d.get('facility_count')} source_status={d.get('source_status')} (empty demo screen)"
    else:
        status, ev = "fail", f"demo overview status={demo.get('status')}"
    results.append(score_gate(GATES[1], status, ev))

    # 3. marketplace listing
    product = (evidence.get("product") or {})
    if product.get("id") and product.get("status") in ("limited", "public", "active"):
        status, ev = "pass", f"product={product['id']} status={product.get('status')}"
    elif product.get("id"):
        status, ev = "partial", f"product={product['id']} status={product.get('status')}"
    else:
        status, ev = "fail", "docs/gtm/aws-marketplace-evidence.json has no product.id"
    results.append(score_gate(GATES[2], status, ev))

    # 4. revenue measurement
    rm = evidence.get("revenue_measurement") or {}
    tagged = int(rm.get("tagged_resources") or 0)
    if tagged >= 1:
        status, ev = "pass", f"tag {rm.get('tag')}={rm.get('value')} on {tagged} resources (checked {rm.get('checked_at')})"
    else:
        status, ev = "fail", "no tagged resources recorded"
    results.append(score_gate(GATES[3], status, ev))

    # 5. architecture details
    ad = evidence.get("architecture_details") or {}
    ad_status = (ad.get("status") or "").lower()
    if ad_status == "approved":
        status, ev = "pass", f"approved {ad.get('approved_at', '')} pattern={ad.get('pattern')}"
    elif ad_status == "submitted":
        status, ev = "partial", f"submitted {ad.get('submitted_at', '')} pattern={ad.get('pattern')} (awaiting AWS review)"
    else:
        status, ev = "fail", f"architecture_details status={ad_status or 'absent'}"
    results.append(score_gate(GATES[4], status, ev))

    # 6. security pack
    status, ev = _file_gate(REPO / "docs" / "SECURITY_PACK.md", 1500)
    results.append(score_gate(GATES[5], status, ev))

    # 7. offer pack
    ent = REPO / "docs" / "offers" / "DCC-ENTERPRISE-OFFER.md"
    aud = REPO / "docs" / "offers" / "DCC-CAMPUS-DECISION-AUDIT.md"
    have_ent, have_aud = ent.exists() and ent.stat().st_size >= 1500, aud.exists() and aud.stat().st_size >= 1000
    if have_ent and have_aud:
        status, ev = "pass", f"{ent.relative_to(REPO)} + {aud.relative_to(REPO)}"
    elif have_ent or have_aud:
        status, ev = "partial", "one of the two offer documents exists"
    else:
        status, ev = "fail", "docs/offers/ documents missing"
    results.append(score_gate(GATES[6], status, ev))

    # 8. decision memo
    status, ev = _file_gate(REPO / "artifacts" / "gtm" / "decision-memo.md", 800)
    results.append(score_gate(GATES[7], status, ev))

    return results


def _append_history(path: Path, record: dict[str, Any]) -> dict[str, Any]:
    history: list[dict[str, Any]] = []
    if path.exists():
        try:
            history = json.loads(path.read_text())
        except Exception:
            history = []
    previous = history[-1] if history else None
    history.append(record)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(history, indent=2))
    delta = None
    if previous is not None:
        delta = round(record["score"] - previous.get("score", 0), 2)
    return {"runs": len(history), "previous_score": previous.get("score") if previous else None, "score_delta": delta}


def _markdown(report: dict[str, Any]) -> str:
    lines = [
        "# DCC — commercial readiness",
        "",
        f"**Generated:** {report['generated_at']}  ·  **Base URL:** {report['base_url']}",
        "",
        f"**Score:** {report['evaluation']['score']} / {report['evaluation']['max_score']} "
        f"({report['evaluation']['percent']}%) — **{report['evaluation']['verdict']}**",
        "",
        "| Gate | Weight | Status | Score | Evidence |",
        "|---|---|---|---|---|",
    ]
    for g in report["evaluation"]["gates"]:
        lines.append(f"| {g['title']} | {g['weight']} | {g['status']} | {g['score']} | {g['evidence']} |")
    lines += ["", "## Benchmarks (measured, live)", "", "| Probe | Status | n | p50 ms | p95 ms |", "|---|---|---|---|---|"]
    for name, b in report["benchmarks"].items():
        lines.append(
            f"| {name} | {b['status']} | {b['latency']['n']} | {b['latency']['p50_ms']} | {b['latency']['p95_ms']} |"
        )
    ev = report["evolution"]
    lines += [
        "",
        "## Evolution — offer mix (illustrative)",
        "",
        f"_{ev['disclaimer']}_",
        "",
        f"baseline objective **${ev['baseline']['objective_usd']:,.0f}** per qualified conversation → "
        f"best **${ev['best']['objective_usd']:,.0f}** (+{ev['lift_percent']}%)",
        "",
        "| Gen | Objective $ | Contract value $ | platform | onboarding | module | audit fee |",
        "|---|---|---|---|---|---|---|",
    ]
    for g in ev["generations"]:
        m = g["mix"]
        lines.append(
            f"| {g['generation']} | {g['objective_usd']:,.0f} | {g['contract_value']:,} | "
            f"{m['platform_annual']:,} | {m['onboarding']:,} | {m['module']:,} | {m['audit_fee']:,} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base-url", default="https://dcc.a2zsoc.com")
    ap.add_argument("--api-key-file", default=str(Path.home() / ".hermes/secrets/dcc_ops_key.txt"))
    ap.add_argument("--demo-api-key-file", default=str(Path.home() / ".hermes/secrets/dcc_demo_key.txt"))
    ap.add_argument("--tenant", default="4507264e-5732-47d3-9198-29e106ae1224")
    ap.add_argument("--demo-tenant", default=DEMO_TENANT)
    ap.add_argument("--samples", type=int, default=5)
    ap.add_argument("--out-dir", default=str(REPO / "artifacts" / "gtm"))
    ap.add_argument("--generations", type=int, default=8)
    args = ap.parse_args(argv)

    base = args.base_url.rstrip("/")
    key = _read_key(args.api_key_file)
    demo_key = _read_key(args.demo_api_key_file) or key
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    health = _probe_samples(f"{base}/healthz", args.samples)
    ready = _probe_samples(f"{base}/readyz", args.samples)
    apex = _probe_samples(f"{base}/v2/overview?tenant_id={args.tenant}", max(3, args.samples), key)
    demo = _probe_samples(f"{base}/v2/overview?tenant_id={args.demo_tenant}&demo=synthetic", 3, demo_key)

    evidence = _load_evidence()
    results = build_gate_results(health, ready, apex, demo, evidence)
    evaluation = evaluate(results)
    evolution = evolve_offer(DEFAULT_BASELINE, generations=args.generations)

    report: dict[str, Any] = {
        "generated_at": _now(),
        "base_url": base,
        "tenant": args.tenant,
        "demo_tenant": args.demo_tenant,
        "illustrative": True,
        "disclaimer": ILLUSTRATIVE_DISCLAIMER,
        "benchmarks": {
            "healthz": {k: v for k, v in health.items() if k != "json"},
            "readyz": {k: v for k, v in ready.items() if k != "json"},
            "overview_tenant": {k: v for k, v in apex.items() if k != "json"},
            "overview_demo": {k: v for k, v in demo.items() if k != "json"},
        },
        "evaluation": evaluation,
        "evolution": evolution,
    }

    (out_dir / "readiness.json").write_text(json.dumps(report, indent=2))
    (out_dir / "readiness.md").write_text(_markdown(report))
    hist = _append_history(
        out_dir / "history.json",
        {
            "generated_at": report["generated_at"],
            "score": evaluation["score"],
            "percent": evaluation["percent"],
            "verdict": evaluation["verdict"],
            "healthz_p50_ms": health["latency"]["p50_ms"],
            "readyz_p50_ms": ready["latency"]["p50_ms"],
        },
    )

    print(f"score {evaluation['score']}/{evaluation['max_score']} ({evaluation['percent']}%) -> {evaluation['verdict']}")
    for g in evaluation["gates"]:
        print(f"  [{g['status']:7}] {g['id']:22} {g['score']:>2}/{g['weight']:<2} {g['evidence'][:90]}")
    print(f"history: runs={hist['runs']} previous={hist['previous_score']} delta={hist['score_delta']}")
    print(f"wrote {out_dir / 'readiness.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
