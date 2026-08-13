provider "aws" {
  region = var.aws_region
}

locals {
  name_prefix = "trust-document-intelligence-${var.environment}"
}

# Infrastructure is intentionally added in the AWS processing milestone.
# Planned resources: S3 document bucket, SQS queue/DLQ, DynamoDB batch/document
# tables, processing compute, IAM, logging, and secrets/configuration boundaries.
