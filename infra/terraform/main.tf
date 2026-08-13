provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "trust-document-intelligence"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}

data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

locals {
  name_prefix = "trust-document-intelligence-${var.environment}"
  bucket_name = "${local.name_prefix}-${data.aws_caller_identity.current.account_id}-${var.aws_region}"
  bedrock_invoke_resources = [
    for arn in split(",", var.bedrock_invoke_resources_csv) : trimspace(arn)
    if trimspace(arn) != ""
  ]
}
