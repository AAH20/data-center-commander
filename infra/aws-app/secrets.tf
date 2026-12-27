resource "random_password" "app" {
  length  = 32
  special = false # URL-safe: this password goes into a postgresql:// DSN
}

locals {
  master_credentials = jsondecode(data.aws_secretsmanager_secret_version.master.secret_string)

  # dcc_app is NOSUPERUSER NOBYPASSRLS (created by 99_app_role.sql), so row level
  # security is actually enforced for it. The master user bypasses RLS and must
  # never be the application's DSN.
  app_database_url = "postgresql://dcc_app:${random_password.app.result}@${aws_db_instance.this.address}:5432/${var.db_name}?sslmode=require"

  admin_database_url = "postgresql://${urlencode(local.master_credentials.username)}:${urlencode(local.master_credentials.password)}@${aws_db_instance.this.address}:5432/${var.db_name}?sslmode=require"
}

data "aws_secretsmanager_secret_version" "master" {
  secret_id = aws_db_instance.this.master_user_secret[0].secret_arn
}

# Plain-string secrets: ECS `secrets` with a bare secret ARN copies the whole
# string into the environment variable (no JSON key indirection).

resource "aws_secretsmanager_secret" "database_url" {
  name                    = "/dcc/database-url"
  description             = "DCC application DSN (dcc_app role, RLS enforced)"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "database_url" {
  secret_id     = aws_secretsmanager_secret.database_url.id
  secret_string = local.app_database_url
}

resource "aws_secretsmanager_secret" "admin_database_url" {
  name                    = "/dcc/admin-database-url"
  description             = "DCC master DSN - bootstrap/one-off tasks only, never the service"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "admin_database_url" {
  secret_id     = aws_secretsmanager_secret.admin_database_url.id
  secret_string = local.admin_database_url
}

resource "aws_secretsmanager_secret" "app_password" {
  name                    = "/dcc/app-password"
  description             = "Password for the dcc_app role (set by scripts/bootstrap_db.py)"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "app_password" {
  secret_id     = aws_secretsmanager_secret.app_password.id
  secret_string = random_password.app.result
}

resource "aws_secretsmanager_secret" "api_keys" {
  name                    = "/dcc/api-keys"
  description             = "Legacy DCC_API_KEYS bootstrap entries: tenant-uuid:sha256hex"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "api_keys" {
  secret_id     = aws_secretsmanager_secret.api_keys.id
  secret_string = var.dcc_api_keys != "" ? var.dcc_api_keys : local.placeholder_api_key

  lifecycle {
    # Operator-updated after the first key is minted; Terraform must not revert it.
    ignore_changes = [secret_string]
  }
}
