# AWS Marketplace Listing — Data Center Commander (DCC)

**Product:** Data Center Commander (DCC) — data-center lifecycle decision support  
**Seller:** Apex Growth Systems LLC (Arizona, ACC 25121151; EIN 61-2391219)  
**Offering type:** SaaS subscription (managed) + self-hosted container (private offer)  
**Category:** Infrastructure → Data Center Management / Cloud Operations (final selection from the Partner Central taxonomy)  
**Sub-category:** Capacity planning, energy & carbon, lifecycle economics, evidence & audit  
**Region:** Global; primary GTM MENA + emerging markets  
**Container images:** `ghcr.io/aah20/data-center-commander` (+ `ghcr.io/aah20/data-center-commander/iac-scanner`, `.../log-processor`)  
**Source:** https://github.com/AAH20/data-center-commander (AGPL-3.0) · Commercial terms: `LICENSE-COMMERCIAL.md`  
**Version:** `0.1.0`, commit `2f729bd`

---

## 1. Product Description

### Short description (≤ 100 words)

Data Center Commander (DCC) is an open, operator-centered decision-support system for the full data-center lifecycle — from utility boundary to useful compute. One command view covers energy and carbon, capacity and resilience, estate and lifecycle, reliability, sizing and economics, operations queue, and audit-ready evidence. Versioned read-only adapters cover cloud pricing, EPMS, CMMS, BMS, metering, Redfish, utility, weather and hypervisor sources. Every transformation is hash-chained for provenance and PostgreSQL row-level security isolates tenants. DCC recommends and evidences; it never controls facilities.

### Long description

Data Center Commander is an open, operator-centered system for governing the full data-center lifecycle — from the utility boundary to useful compute — in one command view.

**Core capabilities**
- **14-section command center UI:** Command Picture, Energy & Carbon, Data Science & BI, Sizing & Economics, Placement Tradeoffs, Capacity & Resilience, Estate & Lifecycle, Reliability, Operations Queue, Integrations, Evidence & Audit, Suggested Workloads, Critical & GRC.
- **Read-only `/v2` API** (FastAPI on uvicorn, psycopg3 / PostgreSQL) — every endpoint requires an API key, and every tenant table carries forced PostgreSQL row-level security.
- **Portable PostgreSQL schema — 53 tables** covering the full lifecycle: hash-chained evidence events, immutable placement comparison snapshots, estimate-to-actual cost tracking with price pinning, asset relationship topology, capacity snapshots across 9 dimensions, KPI observations with quality status and provenance.
- **Nine versioned read-only adapters** — cloud pricing (AWS/Azure/GCP), EPMS, CMMS, BMS, metering (Modbus TCP / BACnet/IP / SNMP), OEM Redfish, utility gateway, weather/grid carbon, hypervisor (vCenter, KVM/libvirt, Hyper-V). Bounded, never persist data, never follow redirects.
- **Economics engine** — unit economics (cost/kWh, cost/kW-year, cost/rack-year, cost/work-unit, equivalent annual cost), bottom-up estimating, TCO scenarios, versioned price engine, tariff calculations (flat, tiered, time-of-use, demand), estimate-to-actual reconciliation.
- **Forecasting** — load (moving average, Holt-Winters, linear trend), tariff-aware price projection, failure risk, anomaly detection, drift detection (PSI/KS), calibration, walk-forward backtesting.
- **Quality & validation** — multi-dimensional quality scoring, 15 consistency validators, 41 entity validators, time-series alignment and gap detection.
- **Provenance & lineage** — SHA-256 hash-chained transformation steps with chain verification, tenant-scoped.
- **Observability** — structured JSON logs, correlation IDs, SLO tracking.
- **Infrastructure as code** — Terraform modules and environment stacks, Kubernetes/Kustomize manifests, OpenShift manifests, Dockerfiles for API, async, IaC scanner and log processor.

**Deployment:** managed SaaS by A2Z SOC, or self-hosted container on your own AWS account.

**Safety boundary:** DCC is a decision-support system. It has no facility control path — it reads, models, forecasts and evidences; it does not actuate.

---

## 2. Pricing Tiers

> **Illustrative only — not yet configured as AWS Marketplace offers.** Numbers are a pricing proposal pending approval and Partner Central configuration.

| Tier | Monthly (USD) | Annual (USD) | Target customer | Scope |
|---|---|---|---|---|
| **Starter** | $499 | $4,990 | Single-site operators | 1 tenant, up to 3 facilities; all UI modules; read-only adapters; evidence ledger; API access |
| **Professional** | $1,499 | $14,990 | Multi-site operators, colocation | Up to 5 tenants, up to 25 facilities; full economics + forecasting suites; priority email support |
| **Enterprise** | $4,999 | $49,990 | Enterprises, sovereign DC programs | Unlimited tenants/facilities; self-hosted or dedicated deployment; custom adapter work; named support; contractual SLA target 99.9% |

**Annual discount:** 2 months free (annual = 10 × monthly).  
**Marketplace billing:** AWS Marketplace contract pricing — AWS handles invoicing, tax and payout.  
**Refunds:** 14 days, via aah@a2zsoc.com (to be formalized in the listing's refund policy).

---

## 3. Technical Details

| Attribute | Value |
|---|---|
| Delivery method | SaaS (managed) + self-hosted container (private offer) |
| Runtime | Python ≥ 3.11; FastAPI on uvicorn (`dcc.api_async:app`); psycopg3 + PostgreSQL |
| Local ports | API `8790`, UI `8795` |
| Database | PostgreSQL; 53-table schema with forced RLS; portable SQL (Supabase adapter optional) |
| Authentication | API key (`X-API-Key` header); tenant-scoped keys; mismatched `tenant_id` → 403 |
| Evidence | SHA-256 hash-chained steps, chain verification, tenant-scoped lineage |
| Adapters | 9 read-only families (see above); contract-tested with mocks |
| IaC | Terraform modules, Kubernetes/Kustomize, OpenShift, Dockerfiles |
| Observability | JSON structured logs, correlation IDs, SLO tracking, optional OpenTelemetry |
| Encryption | TLS in transit; AES-256 at rest (deployment-dependent) |
| Support | aah@a2zsoc.com |

---

## 4. Target Verticals

1. Colocation and wholesale data-center operators
2. Enterprise data-center and infrastructure teams
3. AI compute / GPU cluster operators (energy-to-compute economics)
4. Energy-adjacent infrastructure and utility-scale compute programs
5. MENA sovereign and emerging-market data-center programs

---

## 5. Key Differentiators

| Differentiator | DCC | Typical DCIM / DC-planning tools |
|---|---|---|
| Licensing | AGPL-3.0 core, self-hostable; commercial dual license | Proprietary, closed |
| Evidence | Hash-chained provenance on every transformation | Log exports, no chain |
| Adapter discipline | Bounded, read-only, never persists data | Write-capable agents |
| Economics | Built-in TCO, tariff and price-pinning engine | Separate spreadsheet / BI |
| Safety boundary | No facility control path by design | Actuation / write paths |
| Tenant isolation | Forced PostgreSQL RLS, fail-closed | Often app-level filtering |

---

## 6. AWS Marketplace Categories & Keywords

**Primary category:** Infrastructure (alternate: Cloud Operations)  
**Sub-categories:** Data Center Management; Capacity Planning; Cost & Energy Analytics  
**Keywords:** data center lifecycle, DCIM, capacity planning, PUE, energy, carbon, TCO, lifecycle economics, evidence, audit trail, data center operations, MENA

---

## 7. Listing Assets Required

- **Product name:** Data Center Commander (DCC)
- **Logo:** `docs/listing-assets/logo-mark-{120,300,600}.png` (1:1, white background — prepared)
- **Listing images (780×439 PNG):** `docs/listing-assets/01..05-*.png` (5 prepared)
- **Ready-to-paste copy + pricing dimensions:** `AWS_MARKETPLACE_FIELDS.md`
- **Screenshots:** 13 exist in `docs/media/` (`command-picture.jpg`, `energy-carbon.jpg`, `capacity-resilience.jpg`, `estate-lifecycle.jpg`, `reliability.jpg`, `sizing-economics.jpg`, `placement-tradeoffs.jpg`, `evidence-audit.jpg`, `integrations.jpg`, `operations-queue.jpg`, `data-science-bi.jpg`, `suggested-workloads.jpg`, `critical-grc.jpg`) plus `docs/media/overview.gif`
- **Video demo:** 2–3 minute walkthrough (to record) using the synthetic demo: `http://127.0.0.1:8795/?tenant_id=dcc00000-0000-4000-8000-000000000001&demo=synthetic`
- **Documentation:** `README.md`, `BENCHMARKS.md`, `BENCHMARKS-IAC.md`, OpenAPI at `/openapi.json`
- **Support contact:** aah@a2zsoc.com
- **EULA:** `LICENSE-COMMERCIAL.md` (or the AWS Marketplace standard EULA)

---

## 8. Pre-Submission Gaps

| Gap | Status |
|---|---|
| Partner Central product record | Created — `prod-zr6zp37o33hx6` (type Software → SaaS) |
| Step 2 delivery configuration | Complete — SaaS delivery option, Fulfillment URL `https://a2zsoc.com/api/marketplace/onboard?product=dcc` |
| Step 3 procurement — public offer | **Created & Active** — `offer-erhrz26hoenws`; contract pricing; 1-month $499/$1,499/$4,999 · 12-month $4,990/$14,990/$49,990; SCMP; all countries |
| SaaS fulfillment endpoints (ResolveCustomer + GetEntitlements, like GRC_Claw) | Shared a2z-soc route live; DCC landing page not built yet (redirects to /?marketplace=connected&product=dcc) |
| Hosted SaaS staging URL | None live (`a2zsoc.com/<path>` returns the SPA shell) |
| Logo | Prepared: `docs/listing-assets/logo-mark-*.png` |
| Demo video | Not recorded |
| Pricing approval | Figures above are a proposal |
| Support policy / refund policy / SLA text | To be formalized for the listing |
| Security questionnaire / data-residency statement | To be completed in Partner Central |

---

## 9. Go-to-Market Notes

- Lead with the evidence + safety-boundary position (decision support, no control path) — it differentiates from write-capable DCIM.
- Anchor on the energy-to-compute economics story for AI/GPU data centers.
- MENA sovereign data-center programs as the beachhead; broker channel as the reseller path.
- **No fabricated metrics:** do not state customer counts, revenue, or measured uptime without real measured data.

---

**Evidence level:** Product description, features and technical details are taken from the repository at commit `2f729bd` (`README.md`, `pyproject.toml`, `docs/media/`, CI workflows). The repository states this is a decision-support system: adapters are contract-tested with mocks, forecasts are not validated at production accuracy, and there is no facility control path. Pricing figures are illustrative pending approval and AWS Marketplace configuration.
