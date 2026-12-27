resource "aws_cloudwatch_log_group" "app" {
  name              = "/ecs/${local.name}"
  retention_in_days = var.log_retention_days

  tags = { Name = "${local.name}-logs" }
}

resource "aws_ecs_cluster" "this" {
  name = local.name

  setting {
    # Container Insights is billed per metric; the app ships its own /metrics.
    name  = "containerInsights"
    value = "disabled"
  }

  tags = { Name = "${local.name}-cluster" }
}

locals {
  app_environment = [
    { name = "DCC_SERVICE_NAME", value = "data-center-commander" },
    { name = "DCC_TRACING_ENABLED", value = "false" },
  ]

  app_secrets = [
    { name = "DCC_DATABASE_URL", valueFrom = aws_secretsmanager_secret.database_url.arn },
    { name = "DCC_API_KEYS", valueFrom = aws_secretsmanager_secret.api_keys.arn },
  ]

  log_options = {
    "awslogs-group"         = aws_cloudwatch_log_group.app.name
    "awslogs-region"        = var.region
    "awslogs-stream-prefix" = "app"
  }
}

resource "aws_ecs_task_definition" "app" {
  family                   = local.name
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = tostring(var.app_cpu)
  memory                   = tostring(var.app_memory)
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn

  container_definitions = jsonencode([
    {
      name      = "app"
      image     = local.app_image
      essential = true
      portMappings = [
        { containerPort = 8790, hostPort = 8790, protocol = "tcp" }
      ]
      environment = local.app_environment
      secrets     = local.app_secrets
      logConfiguration = {
        logDriver = "awslogs"
        options   = local.log_options
      }
      healthCheck = {
        command     = ["CMD-SHELL", "curl -sf http://127.0.0.1:8790/healthz || exit 1"]
        interval    = 30
        timeout     = 5
        retries     = 3
        startPeriod = 30
      }
    }
  ])

  tags = { Name = "${local.name}-task" }
}

# One-off task: applies database/schema.sql, migrations/*.sql and
# database/init/99_app_role.sql, then sets dcc_app's password and verifies the
# result. The image's ENTRYPOINT is scripts/run-local.py, so entryPoint (not
# command) has to be overridden.
resource "aws_ecs_task_definition" "bootstrap" {
  family                   = "${local.name}-bootstrap"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = tostring(var.app_cpu)
  memory                   = tostring(var.app_memory)
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn

  container_definitions = jsonencode([
    {
      name        = "bootstrap"
      image       = local.app_image
      essential   = true
      entryPoint  = ["python", "scripts/bootstrap_db.py"]
      command     = []
      environment = []
      secrets = [
        { name = "DCC_ADMIN_DATABASE_URL", valueFrom = aws_secretsmanager_secret.admin_database_url.arn },
        { name = "DCC_DATABASE_URL", valueFrom = aws_secretsmanager_secret.database_url.arn },
        { name = "DCC_APP_PASSWORD", valueFrom = aws_secretsmanager_secret.app_password.arn },
      ]
      logConfiguration = {
        logDriver = "awslogs"
        options   = merge(local.log_options, { "awslogs-stream-prefix" = "bootstrap" })
      }
    }
  ])

  tags = { Name = "${local.name}-bootstrap-task" }
}

resource "aws_ecs_service" "app" {
  name            = local.name
  cluster         = aws_ecs_cluster.this.id
  task_definition = aws_ecs_task_definition.app.arn
  desired_count   = var.desired_count
  launch_type     = "FARGATE"

  health_check_grace_period_seconds  = 60
  deployment_maximum_percent         = 200
  deployment_minimum_healthy_percent = 0

  network_configuration {
    subnets          = aws_subnet.public[*].id
    security_groups  = [aws_security_group.app.id]
    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.app.arn
    container_name   = "app"
    container_port   = 8790
  }

  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }

  # The deploy workflow registers a new task-definition revision on every push.
  # Without this, a later `terraform apply` would roll the service back to the
  # revision Terraform created and undo the deployment.
  lifecycle {
    ignore_changes = [task_definition]
  }

  depends_on = [
    aws_iam_role_policy.execution_secrets,
    aws_lb_listener.https,
  ]

  tags = { Name = "${local.name}-service" }
}
