# Deploy Data Center Commander on AWS

This deployment targets account 767855928083 in us-east-1. It creates billable
Fargate, ALB, RDS, ECR, Secrets Manager and CloudWatch resources. An operator
with the appropriate AWS permissions performs the apply. The GitHub workflow
only builds images and rolls the service after the operator enables it.

## Prerequisites

Install Terraform 1.10+, AWS CLI v2, Docker with linux/amd64 build support,
GitHub CLI and actionlint. Authenticate to the intended AWS account and verify
it with `aws sts get-caller-identity`. Keep Terraform state and plans private.
They contain the application password and both database DSNs. Restrict access
to the state bucket and enable encryption and versioning. Do not commit
tfvars, plans, credentials or state.

Create the state bucket once if it does not already exist. Confirm ownership
before using an existing bucket.

```bash
aws sts get-caller-identity
aws s3api create-bucket --bucket dcc-tfstate-767855928083 --region us-east-1
aws s3api put-bucket-versioning --bucket dcc-tfstate-767855928083 --versioning-configuration Status=Enabled
aws s3api put-public-access-block --bucket dcc-tfstate-767855928083 --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws s3api put-bucket-encryption --bucket dcc-tfstate-767855928083 --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'
```

If the GitHub OIDC provider already exists, supply its ARN in
`TF_VAR_github_oidc_provider_arn`. Find it using
`aws iam list-open-id-connect-providers` and inspect it with
`aws iam get-open-id-connect-provider --open-id-connect-provider-arn "$ARN"`.
Use an approved secret manager to inject a unique URL-safe app password into
`TF_VAR_app_password` (at least 24 characters). Retain it securely for the
same value on subsequent applies. The optional `TF_VAR_api_keys` defaults to
empty. Do not put credentials in shell history.

## Apply and validate DNS

From the repository root

```bash
terraform -chdir=infra/aws-app init
terraform -chdir=infra/aws-app fmt -check -recursive
terraform -chdir=infra/aws-app validate
terraform -chdir=infra/aws-app apply -target=aws_acm_certificate.this
terraform -chdir=infra/aws-app output -json acm_validation_record
```

Add the returned CNAME in Cloudflare DNS with proxy disabled. Use the
complete record name and value returned by Terraform. Wait for ACM to validate
it before the full apply. If the certificate is already issued, reuse the
validation record for renewal.

For the initial image, create ECR first and push the bootstrap image before
the full apply. This avoids launching a task that references an absent image.

```bash
terraform -chdir=infra/aws-app apply -target=aws_ecr_repository.this
REG=$(aws sts get-caller-identity --query Account --output text).dkr.ecr.us-east-1.amazonaws.com
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin "$REG"
docker build --platform linux/amd64 -t "$REG/dcc:bootstrap" .
docker push "$REG/dcc:bootstrap"
TF_VAR_service_desired_count=0 terraform -chdir=infra/aws-app apply
terraform -chdir=infra/aws-app output
```

The first full apply sets the service desired count to zero. This allows the
bootstrap task to initialize the database before the ALB checks application readiness.

## Bootstrap

Use the output `bootstrap_network` for the subnet and security group IDs.
The task has a public IP for outbound access and connects to private RDS.

```bash
NET=$(terraform -chdir=infra/aws-app output -json bootstrap_network | jq -c '{awsvpcConfiguration:{subnets:.subnets,securityGroups:.security_groups,assignPublicIp:"ENABLED"}}')
TASK=$(aws ecs run-task --region us-east-1 --cluster dcc --launch-type FARGATE --task-definition dcc-bootstrap --network-configuration "$NET" --query 'tasks[0].taskArn' --output text)
aws ecs wait tasks-stopped --region us-east-1 --cluster dcc --tasks "$TASK"
aws ecs describe-tasks --region us-east-1 --cluster dcc --tasks "$TASK" --query 'tasks[0].containers[].{name:name,exitCode:exitCode,reason:reason}'
aws logs tail /ecs/dcc --region us-east-1 --since 15m
```

Require exit code 0. A partially initialized database needs operator inspection
before any retry. The bootstrap guard skips an existing tenants table.
The `--force` option is reserved for an inspected, recoverable database.

Create the first tenant using the bootstrap task's administrative connection.
The command prints only the tenant UUID in CloudWatch. Use a unique slug and
inspect existing tenants before creating a duplicate.

```bash
CREATE='import os,psycopg; c=psycopg.connect(os.environ["DCC_ADMIN_DATABASE_URL"]); r=c.execute("INSERT INTO dcc.tenants(slug,name) VALUES (%s,%s) RETURNING id", ("apex-ops","Apex Operations")).fetchone(); c.commit(); print(r[0])'
OVERRIDES=$(jq -nc --arg code "$CREATE" '{containerOverrides:[{name:"app",command:["-c",$code]}]}')
TASK=$(aws ecs run-task --region us-east-1 --cluster dcc --launch-type FARGATE --task-definition dcc-bootstrap --network-configuration "$NET" --overrides "$OVERRIDES" --query 'tasks[0].taskArn' --output text)
aws ecs wait tasks-stopped --region us-east-1 --cluster dcc --tasks "$TASK"
aws ecs describe-tasks --region us-east-1 --cluster dcc --tasks "$TASK" --query 'tasks[0].containers[].{name:name,exitCode:exitCode}'
aws logs tail /ecs/dcc --region us-east-1 --since 15m
```

Set `TENANT_UUID` to the UUID from the successful task. Generate a legacy
environment key entry locally in a private terminal

```bash
python -m dcc.keys_cli print-env --tenant "$TENANT_UUID" --name ops
```

Store the printed hash entry in `/dcc/api-keys` using Secrets Manager.
Deliver the raw key securely to its intended operator. Avoid terminal logs and
shell history. The Terraform `api_keys` variable must reflect the same value
before a later apply, or the version can be overwritten. Restart ECS tasks
after changing the secret.

After installing the API key secret, set the matching `TF_VAR_api_keys` securely
for subsequent applies, then start the service with

```bash
terraform -chdir=infra/aws-app apply
aws ecs wait services-stable --region us-east-1 --cluster dcc --services dcc
```

## DNS and verification

Add a DNS-only Cloudflare CNAME for `dcc` pointing to the
`alb_dns_name` output. Keep the ACM validation record in place. Check

```bash
curl -fsS https://dcc.a2zsoc.com/healthz
curl -fsS https://dcc.a2zsoc.com/readyz
aws ecs describe-services --cluster dcc --services dcc --region us-east-1
```

The readiness response must report `ready: true`. Inspect its tenant RLS
assessment as well. Verify an authenticated request with the issued key and
confirm unauthenticated requests to protected routes are rejected.

## Enable deployments

```bash
gh secret set AWS_DEPLOY_ROLE_ARN --repo AAH20/data-center-commander --body "$(terraform -chdir=infra/aws-app output -raw github_deploy_role_arn)"
gh variable set AWS_DEPLOY_ENABLED --repo AAH20/data-center-commander --body true
gh workflow run deploy-aws.yml --repo AAH20/data-center-commander --ref main
gh run list --repo AAH20/data-center-commander --workflow deploy-aws.yml
```

The workflow uses GitHub OIDC and pushes commit-tagged images. It waits for ECS
service stability. Set the variable to false to pause subsequent deployments.
Infrastructure changes remain operator-owned and require a reviewed plan.
