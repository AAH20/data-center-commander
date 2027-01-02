resource "aws_ecs_cluster" "this" {
  name = "dcc"
}

resource "aws_cloudwatch_log_group" "this" {
  name              = "/ecs/dcc"
  retention_in_days = 30
}

locals {
  image = "${aws_ecr_repository.this.repository_url}:${var.initial_image_tag}"
  logs = {
    logDriver = "awslogs"
    options = {
      awslogs-group         = aws_cloudwatch_log_group.this.name
      awslogs-region        = "us-east-1"
      awslogs-stream-prefix = "dcc"
    }
  }
  app_container = {
    name      = "app"
    image     = local.image
    essential = true
    portMappings = [{
      containerPort = 8790
      protocol      = "tcp"
    }]
    environment = [
      { name = "DCC_SERVICE_NAME", value = "data-center-commander" },
      { name = "DCC_TRACING_ENABLED", value = "false" }
    ]
    secrets = [
      { name = "DCC_DATABASE_URL", valueFrom = aws_secretsmanager_secret.this["database-url"].arn },
      { name = "DCC_API_KEYS", valueFrom = aws_secretsmanager_secret.this["api-keys"].arn }
    ]
    healthCheck = {
      command     = ["CMD-SHELL", "curl -sf http://127.0.0.1:8790/healthz || exit 1"]
      interval    = 30
      timeout     = 5
      retries     = 3
      startPeriod = 30
    }
    logConfiguration = local.logs
  }
  bootstrap_container = {
    name       = "app"
    image      = local.image
    essential  = true
    entryPoint = ["python"]
    command    = ["scripts/bootstrap_db.py"]
    secrets = [
      { name = "DCC_ADMIN_DATABASE_URL", valueFrom = aws_secretsmanager_secret.this["admin-database-url"].arn },
      { name = "DCC_APP_PASSWORD", valueFrom = aws_secretsmanager_secret.this["app-password"].arn }
    ]
    logConfiguration = local.logs
  }
}

resource "aws_ecs_task_definition" "app" {
  family                   = "dcc"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn
  container_definitions    = jsonencode([local.app_container])
  runtime_platform {
    operating_system_family = "LINUX"
    cpu_architecture        = "X86_64"
  }
  # The GitHub deploy workflow owns the active revision after initial apply.
  lifecycle {
    ignore_changes = [container_definitions]
  }
}

resource "aws_ecs_task_definition" "bootstrap" {
  family                   = "dcc-bootstrap"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn
  container_definitions    = jsonencode([local.bootstrap_container])
}

resource "aws_ecs_service" "this" {
  name            = "dcc"
  cluster         = aws_ecs_cluster.this.id
  task_definition = aws_ecs_task_definition.app.arn
  desired_count   = var.service_desired_count
  launch_type     = "FARGATE"
  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }
  network_configuration {
    subnets          = aws_subnet.public[*].id
    security_groups  = [aws_security_group.task.id]
    assign_public_ip = true
  }
  load_balancer {
    target_group_arn = aws_lb_target_group.this.arn
    container_name   = "app"
    container_port   = 8790
  }
  lifecycle {
    ignore_changes = [task_definition]
  }
  depends_on = [aws_lb_listener.https, aws_iam_role_policy_attachment.execution, aws_iam_role_policy.secrets, aws_secretsmanager_secret_version.this]
}
