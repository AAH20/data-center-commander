resource "aws_acm_certificate" "this" {
  domain_name       = var.domain_name
  validation_method = "DNS"

  lifecycle {
    create_before_destroy = true
  }

  tags = { Name = "${local.name}-cert" }
}

# DNS for a2zsoc.com is hosted in Cloudflare, not Route 53, so Terraform cannot
# write the validation record itself. Two-step apply:
#   1) terraform apply -target=aws_acm_certificate.this
#   2) add the CNAME printed by `terraform output acm_validation_record` in Cloudflare
#   3) terraform apply            # this resource polls ACM until the cert is ISSUED
resource "aws_acm_certificate_validation" "this" {
  certificate_arn = aws_acm_certificate.this.arn

  timeouts {
    create = "45m"
  }
}
