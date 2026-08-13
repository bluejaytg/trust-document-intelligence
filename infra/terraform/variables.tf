variable "aws_region" {
  description = "AWS region for Document Intelligence resources."
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment."
  type        = string
  default     = "dev"
}

variable "bedrock_model_id" {
  description = "Bedrock model or inference profile ID/ARN used for structured extraction."
  type        = string
}

variable "bedrock_invoke_resources_csv" {
  description = "Comma-separated exact Bedrock resource ARNs allowed for inference. Include the inference profile and all destination foundation-model ARNs when cross-region inference is used."
  type        = string
}

variable "lambda_zip_path" {
  description = "Path to the packaged Lambda runtime zip."
  type        = string
  default     = "../../../build/document-runtime.zip"
}

variable "lambda_source_code_hash" {
  description = "Optional base64 SHA-256 of the Lambda package."
  type        = string
  default     = null
  nullable    = true
}

variable "raw_document_retention_days" {
  description = "Days to retain uploaded source documents before automatic deletion."
  type        = number
  default     = 7
}

variable "state_retention_days" {
  description = "Days before document processing state expires from DynamoDB."
  type        = number
  default     = 14
}

variable "max_document_mb" {
  description = "Maximum document size enforced by the intake Lambda."
  type        = number
  default     = 10
}

variable "pii_score_threshold" {
  description = "Minimum Comprehend PII confidence score used for redaction."
  type        = number
  default     = 0.80
}
