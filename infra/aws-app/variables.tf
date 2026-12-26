variable "domain" {
  type    = string
  default = "dcc.a2zsoc.com"
}

variable "app_password" {
  type        = string
  sensitive   = true
  description = "Strong URL-safe password for the non-superuser dcc_app role."
  validation {
    condition     = length(var.app_password) >= 24 && can(regex("^[A-Za-z0-9_-]+$", var.app_password))
    error_message = "Use at least 24 URL-safe alphanumeric, underscore or hyphen characters."
  }
}

variable "api_keys" {
  type        = string
  sensitive   = true
  default     = ""
  description = "Comma-separated tenant UUID:SHA256 entries. Initially empty; update the secret after bootstrap."
}

variable "initial_image_tag" {
  type        = string
  default     = "bootstrap"
  description = "Existing ECR image tag for the initial task definitions."
}

variable "github_oidc_provider_arn" {
  type        = string
  default     = ""
  description = "Existing account GitHub OIDC provider ARN, or empty to create one."
}
