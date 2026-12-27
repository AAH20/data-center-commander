resource "aws_db_instance" "this" {
  identifier     = "${local.name}-postgres"
  engine         = "postgres"
  engine_version = "16"
  instance_class = var.db_instance_class

  allocated_storage     = 20
  max_allocated_storage = 0
  storage_type          = "gp3"
  storage_encrypted     = true

  db_name  = var.db_name
  username = var.db_username

  # Master password is generated and rotated by RDS into its own Secrets Manager
  # secret. Nothing in this repo ever sees it; bootstrap_db.py reads it from the
  # admin DSN built in secrets.tf.
  manage_master_user_password = true

  publicly_accessible        = false
  multi_az                   = false
  db_subnet_group_name       = aws_db_subnet_group.this.name
  vpc_security_group_ids     = [aws_security_group.db.id]
  backup_retention_period    = 7
  backup_window              = "03:00-04:00"
  maintenance_window         = "sun:04:30-sun:05:30"
  copy_tags_to_snapshot      = true
  auto_minor_version_upgrade = true
  apply_immediately          = false

  deletion_protection       = var.enable_deletion_protection
  skip_final_snapshot       = false
  final_snapshot_identifier = "${local.name}-final-snapshot"

  tags = { Name = "${local.name}-postgres" }

  lifecycle {
    # The snapshot identifier is fixed; a second destroy would collide. Snapshot
    # identifiers only need to be unique while they exist.
    ignore_changes = [final_snapshot_identifier]
  }
}
