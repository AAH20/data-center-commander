# AWS Marketplace — ready-to-paste listing fields: Data Center Commander (DCC)

Use with `AWS_MARKETPLACE_LISTING.md` (dossier). Counts shown are against AWS Partner Central limits.

## Title

Data Center Commander (DCC) — Data Center Lifecycle Decision Support

## Short description (619 / 1,000 chars)

Data Center Commander (DCC) is an open, operator-centered decision-support system for the full data-center lifecycle — from utility boundary to useful compute. One command view covers energy and carbon, capacity and resilience, estate and lifecycle, reliability, sizing and economics, operations queue, and audit-ready evidence. Versioned read-only adapters cover cloud pricing, EPMS, CMMS, BMS, metering, Redfish, utility, weather and hypervisor sources. Every transformation is hash-chained for provenance and PostgreSQL row-level security isolates tenants. DCC recommends and evidences; it never controls facilities.

## Product highlights (3 × ≤500 chars)

1. Evidence, not exports — every transformation is SHA-256 hash-chained with tenant-scoped lineage and chain verification, so operators and auditors can prove what changed, when, and from which source.

2. Read-only by construction — nine versioned adapters (cloud pricing, EPMS, CMMS, BMS, metering, Redfish, utility, weather, hypervisor) are bounded and never persist data. DCC has no facility control path and does not actuate.

3. Energy-to-compute economics — cost/kWh, cost/kW-year, cost/rack-year, PUE, carbon and tariff-aware projections with estimate-to-actual tracking and price pinning, in the same console as capacity and reliability.

## Long description (≤5,000 chars)

## One command view of the whole data-center lifecycle
Data Center Commander (DCC) is an open, operator-centered decision-support system for the full data-center lifecycle — from the utility boundary to useful compute. Energy and carbon, capacity and resilience, estate and lifecycle, reliability, sizing and economics, operations queue, integrations and audit-ready evidence live in one operator console.

## Core capabilities
- **14-section command center UI** — Command Picture, Energy & Carbon, Data Science & BI, Sizing & Economics, Placement Tradeoffs, Capacity & Resilience, Estate & Lifecycle, Reliability, Operations Queue, Integrations, Evidence & Audit, Suggested Workloads, Critical & GRC.
- **Read-only /v2 API** — FastAPI on uvicorn with psycopg3 / PostgreSQL; every endpoint requires an API key (`X-API-Key`), and tenant tables carry forced PostgreSQL row-level security.
- **Portable PostgreSQL schema — 53 tables** covering hash-chained evidence events, immutable placement comparison snapshots, estimate-to-actual cost tracking with price pinning, asset relationship topology, capacity snapshots across 9 dimensions, and KPI observations with quality status and provenance.
- **Nine versioned read-only adapters** — cloud pricing (AWS/Azure/GCP), EPMS, CMMS, BMS, metering (Modbus TCP / BACnet/IP / SNMP), OEM Redfish, utility gateway, weather/grid carbon, hypervisor (vCenter, KVM/libvirt, Hyper-V). Bounded, never persist data, never follow redirects.
- **Economics engine** — unit economics (cost/kWh, cost/kW-year, cost/rack-year, TCO), tariff-aware price projection, estimate-to-actual tracking, price pinning.
- **Forecasting** — load (moving average, Holt-Winters, linear trend), price projection, failure risk, anomaly detection, drift detection (PSI/KS), calibration, walk-forward backtesting.
- **Quality & validation** — multi-dimensional quality scoring, 15 consistency validators, 41 entity validators, time-series alignment and gap detection.
- **Provenance & lineage** — SHA-256 hash-chained transformation steps with chain verification, tenant-scoped.
- **Observability** — structured JSON logs, correlation IDs, SLO tracking.
- **Infrastructure as code** — Terraform modules and environment stacks, Kubernetes/Kustomize, OpenShift manifests, Dockerfiles for API, async, IaC scanner and log processor.

## Deployment options
Managed SaaS by A2Z SOC, or self-hosted container on your own AWS account. API on port 8790 (FastAPI entrypoint `dcc.api_async:app`), operator UI on port 8795.

## Safety boundary
DCC is a decision-support system. It has no facility control path — it reads, models, forecasts and evidences; it does not actuate.

## Pricing — AWS Marketplace contract pricing (proposal)
- **Starter** — $499/month or $4,990/year: 1 tenant, up to 3 facilities, all UI modules, read-only adapters, evidence ledger, API access.
- **Professional** — $1,499/month or $14,990/year: up to 5 tenants, up to 25 facilities, full economics and forecasting suites, priority email support.
- **Enterprise** — $4,999/month or $49,990/year: unlimited tenants and facilities, self-hosted or dedicated deployment, custom adapter work, named support, contractual 99.9% SLA target.
Annual contracts are 10× monthly (2 months free). 1-month or 12-month contracts. Refunds within 14 days via aah@a2zsoc.com.

## Prerequisites
Python ≥3.11 (or the published container images); PostgreSQL; an API key per tenant (`X-API-Key`); for adapters, read-only credentials/endpoints for the systems you connect.

## Evaluation path
Run the synthetic demo locally: `http://127.0.0.1:8795/?tenant_id=dcc00000-0000-4000-8000-000000000001&demo=synthetic`. Read `README.md`, `BENCHMARKS.md`, `BENCHMARKS-IAC.md`, and the OpenAPI document at `/openapi.json`.

## Support and SLAs
Email support at aah@a2zsoc.com: Starter first response within 3 business days; Professional within 1 business day; Enterprise within 2 business hours with a 99.9% monthly uptime target and named support. Escalations: email aah@a2zsoc.com with subject "ESCALATION — <account>".

## Start a pilot
Email aah@a2zsoc.com to schedule a 30-day pilot and scoping call.

## Support details (≤2,000 chars)

Email support at aah@a2zsoc.com. Starter: first response within 3 business days; documentation and benchmarks included. Professional: first response within 1 business day. Enterprise: named support, first response within 2 business hours, 99.9% monthly uptime target. Escalation path: email aah@a2zsoc.com with subject "ESCALATION — <account>". For refunds or billing questions about your AWS Marketplace subscription, contact AWS Marketplace Customer Support.

## Pricing dimensions to create in Partner Central
| Dimension API name | Display name | Monthly | Annual (12-month) |
|---|---|---|---|
| `dcc_starter` | Starter | $499 | $4,990 |
| `dcc_pro` | Professional | $1,499 | $14,990 |
| `dcc_enterprise` | Enterprise | $4,999 | $49,990 |

Contract pricing with upfront payment · 1-month and 12-month terms · SCMP · all countries · 14-day refund via aah@a2zsoc.com.
