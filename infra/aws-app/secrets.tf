data "aws_secretsmanager_secret_version" "master" {
  secret_id = aws_db_instance.this.master_user_secret[0].secret_arn
}

locals {
  master = jsondecode(data.aws_secretsmanager_secret_version.master.secret_string)
  host   = aws_db_instance.this.address
  # RDS-generated passwords can contain URL-reserved characters.
  admin_password = replace(urlencode(local.master.password), "+", "%20")
  database_url   = "postgresql://dcc_app:${var.app_password}@${local.host}:5432/data_center_commander?sslmode=require"
  admin_url      = "postgresql://${local.master.username}:${local.admin_password}@${local.host}:5432/data_center_commander?sslmode=require"
  secret_values = {
    database-url       = local.database_url
    api-keys           = var.api_keys != "" ? var.api_keys : " "
    app-password       = var.app_password
    admin-database-url = local.admin_url
  }
}

resource "aws_secretsmanager_secret" "this" {
  for_each                = toset(["database-url", "api-keys", "app-password", "admin-database-url"])
  name                    = "/dcc/${each.key}"
  recovery_window_in_days = 7
}

resource "aws_secretsmanager_secret_version" "this" {
  for_each      = toset(["database-url", "api-keys", "app-password", "admin-database-url"])
  secret_id     = aws_secretsmanager_secret.this[each.key].id
  secret_string = local.secret_values[each.key]
}
