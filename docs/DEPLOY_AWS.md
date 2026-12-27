# Deploying DCC on AWS — dcc.a2zsoc.com

This is the AWS hosting path for the **Data Center Commander** listing: the
application plane (FastAPI on ECS Fargate + the data in RDS PostgreSQL) and the
control plane (ALB, ECR, Secrets Manager, CloudWatch, ACM) all run in
account `767855928083`, region `us-east-1`.

```
              Internet
                 │  DNS: dcc.a2zsoc.com (Cloudflare CNAME)
                 ▼
        ┌──────────────────┐   :443  ┌───────────────────────────────┐
        │  ALB (2 AZs)     ├────────▶│  ECS Fargate service "dcc"    │
        │  80 → 301 https  │  :8790  │  python scripts/run-local.py  │
        └──────────────────┘         └───────────┬───────────────────┘
                 ▲                                │ postgresql://dcc_app (RLS)
                 │ /readyz health check           ▼
        ┌────────┴─────────┐          ┌───────────────────────────────┐
        │  ACM cert        │          │  RDS PostgreSQL 16            │
        │  dcc.a2zsoc.com  │          │  private subnets, no public IP│
        └──────────────────┘          └───────────────────────────────┘

        ECR ── image · Secrets Manager ── 4 secrets · CloudWatch ── /ecs/dcc
        Every taggable resource: aws-apn-id-767855928083 = pc:4bfgr1gnf695p3y5j3as7t9at
```

The Terraform root module is [`infra/aws-app`](../infra/aws-app). The GitHub
Actions deploy job is [`.github/workflows/deploy-aws.yml`](../.github/workflows/deploy-aws.yml).

---

## What gets created

| Resource | Count | Notes |
|---|---|---|
| VPC `10.20.0.0/16`, 2 public + 2 private subnets | 1 | **No NAT gateway** — tasks run in public subnets with a public IP, and the task SG only admits `:8790` from the ALB SG |
| ALB + target group `dcc-tg` + listeners 80/443 | 1 | Health check is **`/readyz`** (503 until the database is bootstrapped) |
| ACM certificate `dcc.a2zsoc.com` | 1 | DNS validation; the record goes in Cloudflare |
| ECR repository `dcc` | 1 | Scan on push; lifecycle keeps 10 images |
| RDS PostgreSQL 16 `db.t4g.micro` | 1 | 20 GB gp3, encrypted, single AZ, private, managed master password, 7-day backups |
| ECS cluster `dcc`, service `dcc`, task family `dcc` | 1 | Fargate 0.5 vCPU / 1 GiB, 1 task |
| ECS task family `dcc-bootstrap` | 1 | One-off task that applies the schema |
| Secrets Manager: `/dcc/database-url`, `/dcc/admin-database-url`, `/dcc/app-password`, `/dcc/api-keys` | 4 | Plain-string secrets read via ECS `secrets` |
| IAM: execution role, task role, `dcc-github-deploy` + GitHub OIDC provider | 3 | Deploy role trusts only `repo:AAH20/data-center-commander:ref:refs/heads/main` |

~**$52–58/month** at idle (Fargate $18, ALB $16 + LCU, RDS $14, secrets $1.6, logs/storage pennies).

---

## 0. Prerequisites (operator, once)

You need admin credentials for account `767855928083` in `us-east-1`.

```bash
# Terraform state bucket (S3-native locking, Terraform >= 1.10 — no DynamoDB table)
aws s3api create-bucket --bucket dcc-tfstate-767855928083 --region us-east-1
aws s3api put-bucket-versioning --bucket dcc-tfstate-767855928083 \
    --versioning-configuration Status=Enabled
aws s3api put-bucket-encryption --bucket dcc-tfstate-767855928083 \
    --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'

# If the account already has the GitHub OIDC provider, set
# create_github_oidc_provider = false in terraform.tfvars
aws iam list-open-id-connect-providers | grep -i token.actions.githubusercontent.com
```

---

## 1. Apply the infrastructure

```bash
cd infra/aws-app
cp terraform.tfvars.example terraform.tfvars
terraform init
```

**Step A — certificate first** (its validation record has to be added in Cloudflare
before the HTTPS listener can exist):

```bash
terraform apply -target=aws_acm_certificate.this
terraform output acm_validation_record
```

In the Cloudflare dashboard for `a2zsoc.com` add the printed **CNAME** (DNS only,
proxy off). The record name/value come with a trailing dot — Cloudflare strips it.

**Step B — everything else** (~12 minutes, most of it RDS):

```bash
terraform apply          # waits for the ACM cert to reach ISSUED
terraform output
```

Outputs to keep: `alb_dns_name`, `ecr_repository_url`, `github_deploy_role_arn`,
`bootstrap_run_task`, `key_mint_run_task`, `acm_validation_record`.

---

## 2. Enable the deploy job and push the first image

The workflow is dormant until the repository has the role ARN secret and the
`AWS_DEPLOY_ENABLED` variable.

```bash
gh secret set  AWS_DEPLOY_ROLE_ARN --body "$(terraform output -raw github_deploy_role_arn)"
gh variable set AWS_DEPLOY_ENABLED --body true
gh workflow run deploy-aws.yml --ref main
gh run watch
```

From then on every push to `main` that touches `src/`, `ui/`, `database/`,
`Dockerfile`, `pyproject.toml`, `uv.lock`, `scripts/run-local.py`,
`scripts/bootstrap_db.py` or `infra/aws-app/` redeploys.

What the job does: build `linux/amd64` image → push to ECR tag `<commit-sha>` →
register a new revision of task family `dcc` with that image → `update-service
--force-new-deployment` → `aws ecs wait services-stable`.

---

## 3. Bootstrap the database (before the service is scaled up)

`desired_count` is **0** until this has run: the ALB health check is `/readyz`,
which returns 503 on an empty database, so a task started earlier would be killed
by the circuit breaker.

```bash
$(terraform output -raw bootstrap_run_task)

# watch it
aws logs tail /ecs/dcc --since 5m --log-stream-prefix bootstrap
```

Expected log lines:

```
==> dcc tables: 54
==> verification passed
==> created tenant apex-growth-systems (<uuid>)
==> bootstrap complete
tenant_id=<uuid>
```

`scripts/bootstrap_db.py` applies `database/schema.sql`, then
`database/migrations/001–012` in lexical order, then
`database/init/99_app_role.sql`, then sets the `dcc_app` password from the
`/dcc/app-password` secret (replacing the role file's development password) and
verifies the same invariants as `scripts/verify-fresh-deploy.sh`:
≥ 40 tables, the materialized views and `dcc.procedures` / `dcc.evidence_events`
present, `mv_workflow_health` exposing `items` / `overdue` / `mean_age_days`,
and ENABLE + FORCE RLS on `backup_policies`, `dr_test_plans`,
`dr_test_executions`, `dr_metric_measurements`.

Re-running is a no-op ("already bootstrapped"); `--force` re-applies.

---

## 4. Start the service

```bash
# in infra/aws-app
sed -i '' 's/^desired_count *= *0/desired_count = 1/' terraform.tfvars   # or edit by hand
terraform apply
```

Then point DNS at the ALB:

| Type | Name | Target | Proxy |
|---|---|---|---|
| CNAME | `dcc` | `terraform output -raw alb_dns_name` | **DNS only** for bring-up (proxied works once the cert is issued; keep SSL/TLS mode *Full (strict)*) |

Verify:

```bash
curl -s  https://dcc.a2zsoc.com/healthz
curl -s  https://dcc.a2zsoc.com/readyz
curl -sI https://dcc.a2zsoc.com/ | head -1
```

---

## 5. Mint the first API key

Every `/v2` route requires `X-API-Key`. Keys live in `dcc.api_keys` (migration 011),
written by `dcc.keys_cli`; the raw key is printed once.

```bash
# replace <tenant-uuid> with the tenant_id printed by the bootstrap task
$(terraform output -raw key_mint_run_task)

aws logs tail /ecs/dcc --since 5m --log-stream-prefix bootstrap
```

Use the printed `dcc_…` key as `X-API-Key` (the console's left rail has an
"API key" field). Existing keys can be rotated with the same one-off task:
`entryPoint: ["python","-m","dcc.keys_cli","rotate","--id","<key-uuid>"]`.

> The `/dcc/api-keys` secret holds the legacy `DCC_API_KEYS` bootstrap entry
> (`tenant-uuid:sha256hex`). Terraform creates it with a placeholder hash whose
> preimage nobody holds and `ignore_changes`s it, so it can be replaced in
> Secrets Manager without a `terraform apply` reverting it. With the database
> key store in place it is not required for a new key to work.

---

## 6. Verification checklist

```bash
# service state
aws ecs describe-services --cluster dcc --services dcc \
    --query 'services[0].{running:runningCount,desired:desiredCount,taskDef:taskDefinition}'

# the Revenue Measurement tag is on the resources
aws resourcegroupstaggingapi get-resources \
    --tag-filters Key=aws-apn-id-767855928083,Values=pc:4bfgr1gnf695p3y5j3as7t9at \
    --query 'ResourceTagMappingList[].ResourceARN' --output text

# logs
aws logs tail /ecs/dcc --since 10m

# public endpoints
curl -sf https://dcc.a2zsoc.com/healthz && curl -sf https://dcc.a2zsoc.com/readyz
```

---

## Day-2 operations

| Task | Command |
|---|---|
| Deploy | push to `main` (or `gh workflow run deploy-aws.yml`) |
| Roll back | `aws ecs update-service --cluster dcc --service dcc --task-definition dcc:<previous-revision>` |
| Task definition change | edit `infra/aws-app/ecs.tf`, `terraform apply`, then `aws ecs update-service --cluster dcc --service dcc --force-new-deployment` |
| Rotate `dcc_app` password | new value → `/dcc/app-password` → `ALTER ROLE dcc_app PASSWORD …` (bootstrap script `--force` does both) |
| Logs | `aws logs tail /ecs/dcc --follow` |
| Teardown | set `desired_count = 0`, `enable_deletion_protection = false`, `terraform apply`, then `terraform destroy` (leaves a final RDS snapshot) |

## Notes / limits

- **No NAT gateway.** Tasks are in public subnets with a public IP; their only
  inbound rule is `:8790` from the ALB security group. Egress is on the internet
  gateway (needed for ECR, Secrets Manager, CloudWatch). This saves ~$33/month;
  the trade-off is that the task ENI has a public address.
- **Single-AZ by design** for cost. `multi_az = true` on the RDS instance takes
  the database to two AZs.
- **The service always runs as `dcc_app`** (`NOSUPERUSER NOBYPASSRLS`), never
  `dcc_admin`: RLS is inert for superusers, so the app's tenant isolation would
  silently stop applying.
- **This directory does not add a line item for AWS WAF / Shield Advanced.**
  The ALB is internet-facing without WAF; add it if the listing review or a
  customer requires it.
