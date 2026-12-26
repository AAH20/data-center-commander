output "alb_dns_name" {
  value = aws_lb.this.dns_name
}
output "ecr_repository_url" {
  value = aws_ecr_repository.this.repository_url
}
output "acm_certificate_arn" {
  value = aws_acm_certificate.this.arn
}
output "acm_validation_record" {
  value = [for record in aws_acm_certificate.this.domain_validation_options : {
    name  = record.resource_record_name
    value = record.resource_record_value
    type  = record.resource_record_type
  }]
}
output "rds_endpoint" {
  value = aws_db_instance.this.address
}
output "ecs_cluster" {
  value = aws_ecs_cluster.this.name
}
output "ecs_service" {
  value = aws_ecs_service.this.name
}
output "github_deploy_role_arn" {
  value = aws_iam_role.github.arn
}
output "bootstrap_network" {
  value = {
    subnets         = aws_subnet.public[*].id
    security_groups = [aws_security_group.task.id]
  }
}
output "bootstrap_task" {
  value = aws_ecs_task_definition.bootstrap.arn
}
