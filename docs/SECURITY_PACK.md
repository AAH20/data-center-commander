# Data Center Commander — security & due-diligence pack

**Scope:** the hosted service at `https://dcc.a2zsoc.com` (AWS account `767855928083`, `us-east-1`).
**Generated:** 2027-01-02 · every statement below is checkable from the Terraform in
`infra/aws-app/` or from a live probe of the service; gaps are listed in §9 rather than left out.

---

## 1. Architecture

```
buyer browser ──HTTPS──▶ Cloudflare DNS + reverse proxy ──HTTPS──▶ ALB (ACM cert, TLS 1.2+)
                                                                      │
                                                                      ▼
                                              ECS Fargate service "dcc" (FastAPI / uvicorn)
                                                                      │
                                                                      ▼
                                                     RDS PostgreSQL 16 · schema dcc
```

| Component | Detail | Source |
|---|---|---|
| Edge | Cloudflare DNS + reverse proxy (DNS/CDN only — no application compute) | Cloudflare zone `a2zsoc.com` |
| Load balancer | ALB, listener 443 with ACM certificate, `ELBSecurityPolicy-TLS13-1-2-2021-06`; port 80 → 301 | `infra/aws-app/alb.tf` |
| Compute | ECS Fargate service `dcc`, task 0.5 vCPU / 1 GiB, image from ECR tag `<git-sha>`, health check `curl -sf http://127.0.0.1:8790/healthz` | `infra/aws-app/ecs.tf` |
| Database | RDS PostgreSQL 16, `db.t4g.micro`, private (no public endpoint), storage encrypted, single AZ | `infra/aws-app/rds.tf` |
| Backups | RDS automated backups, 7-day retention, deletion protection on | `infra/aws-app/rds.tf` |
| Images | ECR repository `dcc`, scan on push | `infra/aws-app/ecr.tf` |
| Logs | CloudWatch Logs `/ecs/dcc`, 30-day retention | `infra/aws-app/ecs.tf` |
| Deploy | GitHub Actions `deploy-aws.yml` → OIDC role `dcc-github-deploy` (no static AWS keys) | `.github/workflows/deploy-aws.yml` |

## 2. Identity and access

- **Buyer / API clients:** API key in `X-API-Key:` or `Authorization: Bearer <key>`.
  Keys are stored only as SHA-256 hashes (`dcc.api_keys.key_hash`, CHECK constraint
  `^[0-9a-f]{64}$`); the raw key is shown once at issue and never stored.
- **Key lookup:** `dcc.lookup_api_key()` is a SECURITY DEFINER function owned by a
  BYPASSRLS role (`dcc_api_key_reader`), so the tenant is resolved before row-level
  security applies; every subsequent query runs as `dcc_app` under RLS.
- **Observed auth behaviour** (live probe, 2026-12-30): no key → `401`; valid key,
  other tenant's id → `403`; valid key and own tenant → `200`.
- **Internal:** ECS task execution role (pull image, read its own secrets) is separate
  from the task role; no long-lived AWS credentials exist in the image or the repo.
- **Human access:** AWS console/CloudShell only; no shared passwords in the repo.

## 3. Tenant isolation

- Row-level security is **enabled and forced** (`ENABLE` + `FORCE ROW LEVEL SECURITY`) on
  **52 tables**; `/readyz` reports `tenant_rls_tables: 52`, `tenant_rls_unprotected: 0`
  and fails readiness if either changes.
- Policies use `current_setting('dcc.tenant_id')` set per transaction from the
  authenticated key's tenant; the application role `dcc_app` is not a superuser and
  cannot bypass RLS (verified at bootstrap by `scripts/bootstrap_db.py`).
- The service connects with the `dcc_app` DSN only. The admin DSN (`dcc_admin`) is
  never given to the service.

## 4. Data handling

- **What is stored:** facility/asset inventory, meter and telemetry readings, KPI
  observations, operational workflows, evidence events — for the tenant only.
- **Demo data:** the demo tenant is explicitly labelled `synthetic` in every row's
  `provenance` JSON; the API returns `synthetic: true` for it.
- **Read-only posture:** `/healthz` reports `"mode":"read_only","execution_permitted":false`;
  read handlers run inside `SET TRANSACTION READ ONLY`.
- **Encryption:** RDS storage encrypted at rest (KMS); TLS in transit between browser,
  Cloudflare, ALB and the task; Secrets Manager for DSNs and passwords.
- **Evidence integrity:** `dcc.evidence_events` is a SHA-256 hash chain, verifiable
  through `/v2/evidence/verify`.
- **Region:** all application data and backups in `us-east-1` (AWS account 767855928083).

## 5. Secrets

| Secret (Secrets Manager) | Used by |
|---|---|
| `/dcc/database-url` | service (`dcc_app` DSN) |
| `/dcc/app-password` | bootstrap rotation of the app role password |
| `/dcc/admin-database-url` | one-off admin task only (`dcc-bootstrap`) |
| `/dcc/api-keys` | legacy env-style key entries (`tenant_id:sha256`) |

Secrets are injected into the task definition at task start; they are not baked into
the image or the repo.

## 6. Logging and monitoring

- CloudWatch Logs `/ecs/dcc` (30 days).
- ALB health checks (`/readyz`, 200) and ECS deployment circuit breaker
  (`rollback` on failed deployment).
- `/readyz` checks: `database: ok`, `schema: ok`, `tenant_rls: ok`.

## 7. Subprocessors

| Subprocessor | Role | Data |
|---|---|---|
| Amazon Web Services (us-east-1) | hosting: Fargate, RDS, ALB, ECR, Secrets Manager, CloudWatch | all application data |
| Cloudflare | DNS and reverse proxy (TLS edge) | request metadata; no application storage |

## 8. Questions we are usually asked

| Question | Answer |
|---|---|
| Where is data stored? | `us-east-1`, AWS account 767855928083; no other region |
| Is data encrypted at rest / in transit? | Yes — RDS KMS encryption; TLS 1.2+ to the ALB, TLS to the edge |
| Is the tenant data isolated? | Yes — forced RLS on 52 tables, app role cannot bypass, readiness probe asserts it |
| Can the product change my data? | No — the service is read-only (`execution_permitted: false`) |
| Do you hold SOC 2 / ISO 27001? | No — see §9 |
| Who can access the database? | The task role reads the `dcc_app` DSN from Secrets Manager; admin DSN only in the one-off bootstrap task |
| Do you use buyer AWS credentials? | No — the product runs in the seller account and needs no buyer account access |
| How do I delete my data? | Tenant-scoped delete of the tenant's rows (RLS-scoped); a written request is the trigger |
| Where is the architecture diagram? | `docs/listing-assets/` — and the Partner Central Architecture details submission |

## 9. Gaps (current, not aspirational)

- **No SOC 2 Type II or ISO 27001 certification** — no report exists to share.
- **No third-party penetration test** on record.
- **Single-AZ RDS** — no automatic failover; restore-from-backup only (7-day retention).
- **No WAF** in front of the ALB; Cloudflare's proxy is the only edge control.
- **No SSO / SCIM**; access is API-key based.
- **No 24/7 on-call**; support is by email (`aah@a2zsoc.com`) during business hours.
- **Marketplace fulfilment endpoints** are not yet served from the AWS host (the
  Cloudflare worker still answers `/api/marketplace/*`); the buyer onboarding flow
  does not depend on them for the hosted product.

## 10. Contact

`aah@a2zsoc.com` — A2Z SOC · AWS Partner (account 767855928083, us-east-1).
