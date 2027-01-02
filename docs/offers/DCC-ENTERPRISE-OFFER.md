# Data Center Commander — Enterprise offer

> **Illustrative pricing — not a quote.** Figures are planning inputs for the seller
> (A2Z SOC) and become binding only in a signed order form.

**Product:** Data Center Commander (DCC) — hosted at `https://dcc.a2zsoc.com`,
AWS Marketplace product `prod-zr6zp37o33hx6`.
**Buyer profile:** owner/operator of a data-centre portfolio deciding how much capacity
to build, where to put it, and what it costs to run.

---

## 1. Year-one price — USD 300,000

| Line | What it covers | USD |
|---|---|---|
| Platform licence (annual) | Hosted tenant, REST API + console, capacity / energy / cost / DR / evidence modules, up to 25 sites and 25 named users | 180,000 |
| Onboarding | Data-mapping workshop, asset-register import, 12 months of meter/telemetry, KPI baseline, tenant configuration | 80,000 |
| Optimization module | One production optimization run — placement, maintenance routing, capacity or energy allocation — plus the written decision memo | 40,000 |
| **Year one** | | **300,000** |

Multi-year (illustrative): 3-year term at **250,000 / year** (platform line only after
year one; onboarding and module are year-one items).

## 2. What is included

- A dedicated tenant on the hosted AWS deployment (ECS Fargate + RDS PostgreSQL 16,
  row-level security on 52 tables — see `docs/SECURITY_PACK.md`).
- Read-only API (`/v2/*`) and the web console; API keys per tenant.
- KPI model: facility energy, IT energy, PUE, carbon, thermal margin, capacity headroom.
- Capacity snapshots, DR policies and summary, backup runs, compliance controls,
  evidence events (hash-chained, verifiable at `/v2/evidence/verify`).
- One onboarding engagement (remote) and one optimization run with a written memo.
- Support by email, business hours (`aah@a2zsoc.com`).

## 3. What is not included

- Connector build for a non-standard source system (quoted separately).
- Custom model development or on-site work.
- 24/7 support, SSO/SCIM, or a dedicated environment outside the seller account.
- Certification artefacts (SOC 2, ISO 27001) — none exist (see the security pack §9).

## 4. What the buyer provides

| Item | When |
|---|---|
| Named owner and one technical contact | before kickoff |
| Asset register (sites, halls, racks, meters) | week 1 |
| 12 months of meter / telemetry data | week 1 |
| Three representative design or operating documents | week 2 |

## 5. Timeline

| Week | Outcome |
|---|---|
| 0 | Order form signed; tenant provisioned; API key delivered |
| 1 | Data mapping complete; asset register loaded |
| 3 | Telemetry ingested; KPI baseline live in the tenant |
| 6 | Optimization run delivered with the decision memo |

## 6. Terms (headline, illustrative)

- Annual licence, payable in advance. Onboarding and module payable on delivery.
- Data belongs to the buyer; the seller processes it only to provide the service.
- Liability capped at fees paid in the preceding 12 months.
- Termination for cause on 30 days' notice; data exported on request.
- Governing law: `[to be inserted by counsel]`.

## 7. Alternatively: start with the paid audit

See `docs/offers/DCC-CAMPUS-DECISION-AUDIT.md` — USD 20,000, three weeks, credited in
full against the platform if a contract is signed within 30 days.
