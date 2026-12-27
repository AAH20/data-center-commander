output "app_url" {
  description = "Public URL once the Cloudflare CNAME points at the ALB."
  value       = "https://${var.domain_name}"
}

output "alb_dns_name" {
  description = "ALB DNS name - target of the Cloudflare CNAME for dcc.a2zsoc.com (proxy OFF for bring-up)."
  value       = aws_lb.this.dns_name
}

output "acm_certificate_arn" {
  value = aws_acm_certificate.this.arn
}

output "acm_validation_record" {
  description = "Add this CNAME in Cloudflare, then re-run `terraform apply`."
  value = one([
    for o in aws_acm_certificate.this.domain_validation_options : {
      name  = o.resource_record_name
      type  = o.resource_record_type
      value = o.resource_record_value
    }
  ])
}

output "ecr_repository_url" {
  value = aws_ecr_repository.app.repository_url
}

output "ecs_cluster" {
  value = aws_ecs_cluster.this.name
}

output "ecs_service" {
  value = aws_ecs_service.app.name
}

output "rds_endpoint" {
  value = aws_db_instance.this.address
}

output "github_deploy_role_arn" {
  description = "Set as the repo secret AWS_DEPLOY_ROLE_ARN."
  value       = aws_iam_role.github_deploy.arn
}

output "bootstrap_run_task" {
  description = "Run once, after the first image has been pushed to ECR, before scaling the service to 1."
  value       = "aws ecs run-task --cluster ${aws_ecs_cluster.this.name} --launch-type FARGATE --task-definition ${aws_ecs_task_definition.bootstrap.family} --network-configuration 'awsvpcConfiguration={subnets=[${join(",", aws_subnet.public[*].id)}],securityGroups=[${aws_security_group.app.id}],assignPublicIp=ENABLED}'"
}

output "key_mint_run_task" {
  description = "Replace <tenant-uuid> with the tenant_id printed by the bootstrap task."
  value       = "aws ecs run-task --cluster ${aws_ecs_cluster.this.name} --launch-type FARGATE --task-definition ${aws_ecs_task_definition.bootstrap.family} --network-configuration 'awsvpcConfiguration={subnets=[${join(",", aws_subnet.public[*].id)}],securityGroups=[${aws_security_group.app.id}],assignPublicIp=ENABLED}' --overrides '{\"containerOverrides\":[{\"name\":\"bootstrap\",\"entryPoint\":[\"python\",\"-m\",\"dcc.keys_cli\",\"create\",\"--tenant\",\"<tenant-uuid>\",\"--name\",\"ops\"]}]}'"
}

output "revenue_measurement_tag" {
  description = "AWS Revenue Measurement tag applied to every taggable resource."
  value       = "${var.revenue_tag_key}=${var.revenue_tag_value}"
}
