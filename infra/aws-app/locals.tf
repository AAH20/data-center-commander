data "aws_availability_zones" "available" {
  state = "available"
}

data "aws_caller_identity" "current" {}

locals {
  name = "dcc"

  # Two AZs: ALB and the RDS subnet group both require at least two.
  azs = slice(data.aws_availability_zones.available.names, 0, 2)

  common_tags = merge(
    {
      Project     = var.project
      Component   = "aws-app"
      Environment = var.environment
      ManagedBy   = "terraform"
    },
    {
      # AWS Revenue Measurement - Resource Tagging method. Every taggable
      # resource carries this key/value pair; without it the FTR prerequisite
      # "AWS Revenue Measurement enabled" cannot pass.
      (var.revenue_tag_key) = var.revenue_tag_value
    }
  )

  app_image = "${aws_ecr_repository.app.repository_url}:${var.image_tag}"

  # 64 hex zeros: a URL-safe, syntactically valid DCC_API_KEYS entry whose
  # preimage nobody holds. Replaced by the operator after the first key is minted.
  placeholder_api_key = "00000000-0000-0000-0000-000000000000:${join("", [for i in range(32) : "00"])}"
}
