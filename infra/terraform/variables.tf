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

variable "demo_api_key" {
  description = "Demo API key required by the public FastAPI Lambda. This is a demo access control, not end-user authentication."
  type        = string
  sensitive   = true

  validation {
    condition     = length(trimspace(var.demo_api_key)) >= 16
    error_message = "demo_api_key must contain at least 16 characters."
  }
}

variable "cors_allowed_origins_csv" {
  description = "Comma-separated exact browser origins allowed by FastAPI CORS."
  type        = string
  default     = "http://localhost:5173"
}

variable "cors_allowed_origin_regex" {
  description = "Regex for Bolt and StackBlitz preview/host origins allowed by FastAPI CORS."
  type        = string
  default     = "^https://([A-Za-z0-9-]+\\.)*(bolt\\.host|webcontainer-api\\.io|webcontainer\\.io)$"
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
