variable "region" {
  description = "AWS region for the DCC deployment."
  type        = string
  default     = "us-east-1"
}

variable "project" {
  description = "Project tag value."
  type        = string
  default     = "data-center-commander"
}

variable "environment" {
  description = "Environment tag value."
  type        = string
  default     = "prod"
}

variable "vpc_cidr" {
  description = "VPC CIDR. Public subnets take the first /24s, RDS subnets start at +10."
  type        = string
  default     = "10.20.0.0/16"
}

variable "domain_name" {
  description = "Public hostname served by the ALB (DNS lives in Cloudflare, not Route 53)."
  type        = string
  default     = "dcc.a2zsoc.com"
}

variable "db_name" {
  description = "PostgreSQL database name."
  type        = string
  default     = "data_center_commander"
}

variable "db_username" {
  description = "RDS master username. The application never connects as this user."
  type        = string
  default     = "dcc_admin"
}

variable "db_instance_class" {
  description = "RDS instance class."
  type        = string
  default     = "db.t4g.micro"
}

variable "app_cpu" {
  description = "Fargate task CPU units (512 = 0.5 vCPU)."
  type        = number
  default     = 512
}

variable "app_memory" {
  description = "Fargate task memory in MiB."
  type        = number
  default     = 1024
}

variable "desired_count" {
  description = <<-EOT
    ECS service task count. Default 0: the service must not start until the
    bootstrap task has applied the schema, or every task fails its /readyz
    health check. Set to 1 once `dcc-bootstrap` has succeeded.
  EOT
  type        = number
  default     = 0
}

variable "image_tag" {
  description = "ECR image tag the task definition points at. CI registers a new revision with the commit SHA."
  type        = string
  default     = "latest"
}

variable "dcc_api_keys" {
  description = <<-EOT
    Legacy bootstrap value for DCC_API_KEYS: comma-separated "tenant-uuid:sha256hex"
    entries, as printed by `python -m dcc.keys_cli create --tenant <uuid> --name ops`.
    Leave empty at first apply; the placeholder registers a hash no one holds a
    preimage for, and the secret is ignore_changes'd so an operator can update it
    in Secrets Manager without Terraform reverting it.
  EOT
  type        = string
  sensitive   = true
  default     = ""
}

variable "revenue_tag_key" {
  description = "AWS Revenue Measurement resource tag key (aws-apn-id-<partner-central-account-id>)."
  type        = string
  default     = "aws-apn-id-767855928083"
}

variable "revenue_tag_value" {
  description = "AWS Revenue Measurement product code tag value."
  type        = string
  default     = "pc:4bfgr1gnf695p3y5j3as7t9at"
}

variable "github_owner" {
  description = "GitHub organisation owning the repository trusted to deploy."
  type        = string
  default     = "AAH20"
}

variable "github_repo" {
  description = "GitHub repository trusted to deploy (main branch only)."
  type        = string
  default     = "data-center-commander"
}

variable "create_github_oidc_provider" {
  description = <<-EOT
    Set to false if the account already has the GitHub Actions OIDC provider
    (`aws iam list-open-id-connect-providers`). AWS allows one per account.
  EOT
  type        = bool
  default     = true
}

variable "log_retention_days" {
  description = "CloudWatch log retention."
  type        = number
  default     = 30
}

variable "enable_deletion_protection" {
  description = "RDS deletion protection. Keep true in prod; flip for a teardown."
  type        = bool
  default     = true
}
