# DCC — commercial readiness

**Generated:** 2027-01-02T13:16:58Z  ·  **Base URL:** https://dcc.a2zsoc.com

**Score:** 60 / 100 (60.0%) — **close**

| Gate | Weight | Status | Score | Evidence |
|---|---|---|---|---|
| Product is live on AWS (ECS Fargate + RDS behind ALB) | 20 | pass | 20 | healthz=200 p50=538.11ms; readyz=200 ready=true database=ok schema=ok tenant_rls_tables=52 |
| Demo tenant is seeded (first screen shows data, not zero) | 20 | fail | 0 | demo overview status=401 |
| AWS Marketplace product record exists | 10 | pass | 10 | product=prod-zr6zp37o33hx6 status=limited |
| Revenue measurement tag is visible to AWS | 10 | pass | 10 | tag aws-apn-id-767855928083=pc:4bfgr1gnf695p3y5j3as7t9at on 30 resources (checked 2026-12-30) |
| Architecture details submitted for the Deployed-on-AWS badge | 10 | fail | 0 | architecture_details status=draft |
| Security / due-diligence pack written | 10 | pass | 10 | docs/SECURITY_PACK.md (7116 bytes) |
| Offer pack written (enterprise + campus audit) | 10 | pass | 10 | docs/offers/DCC-ENTERPRISE-OFFER.md + docs/offers/DCC-CAMPUS-DECISION-AUDIT.md |
| Decision memo artefact generated from the app | 10 | fail | 0 | missing: artifacts/gtm/decision-memo.md |

## Benchmarks (measured, live)

| Probe | Status | n | p50 ms | p95 ms |
|---|---|---|---|---|
| healthz | 200 | 5 | 538.11 | 643.56 |
| readyz | 200 | 5 | 345.56 | 479.74 |
| overview_tenant | 401 | 5 | 478.02 | 599.42 |
| overview_demo | 401 | 3 | 372.21 | 380.56 |

## Evolution — offer mix (illustrative)

_Illustrative planning model — NOT verified customers, pricing or revenue. Prices and conversion rates are parameters declared by the operator._

baseline objective **$42,500** per qualified conversation → best **$51,871** (+22.05%)

| Gen | Objective $ | Contract value $ | platform | onboarding | module | audit fee |
|---|---|---|---|---|---|---|
| 0 | 42,500 | 300,000 | 180,000 | 80,000 | 40,000 | 20,000 |
| 1 | 45,580 | 330,000 | 190,000 | 90,000 | 50,000 | 25,000 |
| 2 | 48,579 | 360,000 | 200,000 | 100,000 | 60,000 | 30,000 |
| 3 | 49,705 | 380,000 | 210,000 | 110,000 | 60,000 | 30,000 |
| 4 | 50,801 | 400,000 | 220,000 | 120,000 | 60,000 | 30,000 |
| 5 | 51,339 | 410,000 | 230,000 | 120,000 | 60,000 | 30,000 |
| 6 | 51,871 | 420,000 | 240,000 | 120,000 | 60,000 | 30,000 |
| 7 | 51,871 | 420,000 | 240,000 | 120,000 | 60,000 | 30,000 |
| 8 | 51,871 | 420,000 | 240,000 | 120,000 | 60,000 | 30,000 |
