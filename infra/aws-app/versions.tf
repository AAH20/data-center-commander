terraform {
  required_version = ">= 1.10, < 2.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  backend "s3" {
    bucket       = "dcc-tfstate-767855928083"
    key          = "aws-app/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region              = "us-east-1"
  allowed_account_ids = ["767855928083"]
  default_tags {
    tags = {
      Project                 = "data-center-commander"
      ManagedBy               = "terraform"
      aws-apn-id-767855928083 = "pc:4bfgr1gnf695p3y5j3as7t9at"
    }
  }
}
