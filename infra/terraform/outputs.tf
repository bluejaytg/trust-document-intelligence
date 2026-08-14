output "document_bucket" {
  description = "Encrypted source document bucket."
  value       = aws_s3_bucket.documents.bucket
}

output "document_kms_key_arn" {
  description = "Customer managed KMS key used for documents and DynamoDB state."
  value       = aws_kms_key.documents.arn
}

output "state_table" {
  description = "Document processing state table."
  value       = aws_dynamodb_table.state.name
}

output "intake_queue_url" {
  description = "SQS intake queue URL."
  value       = aws_sqs_queue.intake.id
}

output "completion_queue_url" {
  description = "Textract completion queue URL."
  value       = aws_sqs_queue.completion.id
}

output "textract_topic_arn" {
  description = "SNS topic used only for Textract completion metadata."
  value       = aws_sns_topic.textract_completion.arn
}

output "intake_lambda_arn" {
  value = aws_lambda_function.intake.arn
}

output "completion_lambda_arn" {
  value = aws_lambda_function.completion.arn
}

output "api_lambda_arn" {
  description = "Public FastAPI bridge Lambda ARN."
  value       = aws_lambda_function.api.arn
}

output "api_base_url" {
  description = "HTTPS base URL for the public FastAPI bridge."
  value       = aws_lambda_function_url.api.function_url
}
