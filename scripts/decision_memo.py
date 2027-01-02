"""Generate the DCC decision memo from the live tenant (read-only).

Pulls ``/v2/overview`` for one tenant and renders the two-page memo that the
enterprise offer delivers.  Nothing is invented: every number in the memo comes
from the API response, and the synthetic/demo provenance flags are copied
through verbatim.

Usage::

    python scripts/decision_memo.py --tenant <uuid> --api-key-file <path> \
        --out artifacts/gtm/decision-memo.md [--demo synthetic]

Exit codes: 0 memo written, 2 API did not return 200 (memo not written).
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def fetch(base: str, tenant: str, key: str, demo: str | None) -> dict:
    url = f"{base.rstrip('/')}/v2/overview?tenant_id={tenant}"
    if demo:
        url += f"&demo={demo}"
    req = urllib.request.Request(url, headers={"X-API-Key": key, "User-Agent": "dcc-decision-memo/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"decision memo: HTTP {exc.code} from {url}") from exc


def _fmt_value(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:,.4f}".rstrip("0").rstrip(".")
    return str(v)


def _num(v, default=None):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def render(overview: dict, base: str, tenant: str, generated_at: str) -> str:
    kpis = overview.get("kpis") or []
    facilities = overview.get("facility_count", 0)
    source = overview.get("source_status")
    synthetic = overview.get("synthetic")
    latest = overview.get("latest_telemetry_ingested_at")

    lines: list[str] = [
        "# Data Center Commander — Decision memo",
        "",
        f"**Tenant:** `{tenant}`  ·  **Generated:** {generated_at}  ·  **Source:** live `{base}/v2/overview`",
        f"**Facilities:** {facilities}  ·  **Open workflows:** {overview.get('open_workflows', 0)}  ·  "
        f"**Telemetry:** {source}  ·  **Latest reading:** {latest or '—'}",
        f"**Provenance:** synthetic={bool(synthetic)}  ·  synthetic_demo_mode={bool(overview.get('synthetic_demo_mode'))}",
        "",
    ]

    if synthetic:
        lines += [
            "> **Synthetic data.** This tenant's rows carry `provenance.synthetic=true` in the",
            "> database. Numbers below demonstrate the report format; they are not a real estate.",
            "",
        ]

    lines += ["## 1. Baseline", ""]
    if not kpis:
        lines += ["_No KPI observations are stored for this tenant yet._", ""]
    else:
        lines += [
            "| KPI | Value | Unit | Coverage | Uncertainty | Quality |",
            "|---|---|---|---|---|---|",
        ]
        for k in kpis:
            lines.append(
                "| {name} (`{key}`) | {val} | {unit} | {cov} | {unc} | {q} |".format(
                    name=k.get("name") or k.get("metric_key"),
                    key=k.get("metric_key"),
                    val=_fmt_value(k.get("value_numeric")),
                    unit=k.get("unit") or "",
                    cov=_fmt_value(k.get("coverage")),
                    unc=_fmt_value(k.get("uncertainty")),
                    q=k.get("quality_status") or "",
                )
            )
        lines.append("")

    # Findings are derived: weakest coverage first, then any low-coverage KPI.
    findings: list[str] = []
    low = [k for k in kpis if (_num(k.get("coverage"), 1.0) or 1.0) < 0.9]
    for k in sorted(low, key=lambda x: _num(x.get("coverage"), 1.0) or 0.0)[:5]:
        findings.append(
            f"**{k.get('name') or k.get('metric_key')}** — coverage {_fmt_value(k.get('coverage'))} "
            f"({k.get('quality_status') or 'unknown quality'}); the number is usable but the gap should be closed before it is reported upward."
        )
    if facilities == 0:
        findings.append("No active facility is registered for this tenant — the baseline cannot be established until the asset register is loaded.")
    if source and source != "live":
        findings.append(f"Telemetry status is `{source}` — no live readings; connect a meter feed before the next review.")

    lines += ["## 2. Findings", ""]
    if findings:
        lines += [f"- {f}" for f in findings]
    else:
        lines += ["- No coverage or telemetry gaps were flagged by the API for this tenant."]
    lines.append("")

    lines += [
        "## 3. Recommendation",
        "",
        "1. Close the lowest-coverage KPI boundary (see Findings) and re-baseline.",
        "2. Register every active facility and meter so capacity headroom is measured, not assumed.",
        "3. Re-run this memo after the next 30 days of readings before committing to a capacity decision.",
        "",
        "## 4. What would change the answer",
        "",
        "- A change in design IT load or the meter boundary definition.",
        "- Telemetry coverage below the threshold for the KPI being quoted.",
        "- Any facility not present in the asset register (it is not in the baseline).",
        "",
        "---",
        "",
        "_Generated by `scripts/decision_memo.py` from the live API. Read-only; no data was modified._",
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base-url", default="https://dcc.a2zsoc.com")
    ap.add_argument("--tenant", required=True)
    ap.add_argument("--api-key-file", default=str(Path.home() / ".hermes/secrets/dcc_ops_key.txt"))
    ap.add_argument("--demo", default=None, help="pass 'synthetic' to include synthetic rows")
    ap.add_argument("--out", default=str(REPO / "artifacts" / "gtm" / "decision-memo.md"))
    args = ap.parse_args(argv)

    key = Path(args.api_key_file).expanduser().read_text().strip()
    overview = fetch(args.base_url, args.tenant, key, args.demo)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    memo = render(overview, args.base_url, args.tenant, generated_at)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(memo)
    print(f"wrote {out} ({len(memo)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
