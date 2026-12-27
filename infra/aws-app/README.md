# infra/aws-app — DCC on AWS (dcc.a2zsoc.com)

Terraform for the DCC deployment that runs the product on AWS: VPC, ALB + ACM,
ECR, ECS Fargate (app + one-off bootstrap task), RDS PostgreSQL 16, Secrets
Manager, CloudWatch, and the GitHub OIDC deploy role.

**Runbook: [`docs/DEPLOY_AWS.md`](../../docs/DEPLOY_AWS.md)** — read it before
running `terraform apply`; the certificate needs a DNS record added in
Cloudflare between two applies, and the database has to be bootstrapped
(`scripts/bootstrap_db.py`) before the ECS service is scaled to 1.

```bash
terraform init
terraform apply -target=aws_acm_certificate.this   # then add the CNAME in Cloudflare
terraform apply
```

State: S3 `dcc-tfstate-767855928083`, key `aws-app/terraform.tfstate`,
`use_lockfile = true` (Terraform >= 1.10).

Every taggable resource carries the AWS Revenue Measurement tag
`aws-apn-id-767855928083 = pc:4bfgr1gnf695p3y5j3as7t9at`.
