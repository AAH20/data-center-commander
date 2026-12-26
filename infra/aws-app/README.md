# AWS application infrastructure

This root module provisions the DCC application on ECS Fargate, an HTTPS ALB,
private RDS PostgreSQL, ECR, Secrets Manager and CloudWatch. See
[the operator deployment guide](../../docs/DEPLOY_AWS.md) for the two-stage
ACM validation, image bootstrap, database initialization and GitHub OIDC setup.

Use Terraform 1.10 or newer. The provider restricts operations to account
767855928083. State contains sensitive values. Supply `TF_VAR_app_password`
through a secure environment and protect the remote state bucket. An existing
GitHub OIDC provider can be reused through `github_oidc_provider_arn`.
