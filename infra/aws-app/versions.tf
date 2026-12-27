terraform {
  required_version = ">= 1.10.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.60"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # One-off operator state. Create the bucket once before the first init:
  #   aws s3api create-bucket --bucket dcc-tfstate-767855928083 --region us-east-1
  #   aws s3api put-bucket-versioning --bucket dcc-tfstate-767855928083 \
  #       --versioning-configuration Status=Enabled
  # `use_lockfile` is S3-native locking (Terraform >= 1.10) - no DynamoDB table.
  backend "s3" {
    bucket       = "dcc-tfstate-767855928083"
    key          = "aws-app/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = var.region

  default_tags {
    tags = local.common_tags
  }
}
