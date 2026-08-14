resource "aws_cloudwatch_log_group" "intake" {
  name              = "/aws/lambda/${local.name_prefix}-intake"
  retention_in_days = 14
}

resource "aws_cloudwatch_log_group" "completion" {
  name              = "/aws/lambda/${local.name_prefix}-completion"
  retention_in_days = 14
}

resource "aws_cloudwatch_log_group" "api" {
  name              = "/aws/lambda/${local.name_prefix}-api"
  retention_in_days = 14
}

resource "aws_lambda_function" "intake" {
  function_name    = "${local.name_prefix}-intake"
  role             = aws_iam_role.intake.arn
  runtime          = "python3.14"
  handler          = "services.aws_runtime.intake_handler.handler"
  filename         = var.lambda_zip_path
  source_code_hash = var.lambda_source_code_hash
  memory_size      = 512
  timeout          = 120

  reserved_concurrent_executions = -1

  environment {
    variables = {
      STATE_TABLE               = aws_dynamodb_table.state.name
      TEXTRACT_SNS_TOPIC_ARN    = aws_sns_topic.textract_completion.arn
      TEXTRACT_PUBLISH_ROLE_ARN = aws_iam_role.textract_publish.arn
      BEDROCK_MODEL_ID          = var.bedrock_model_id
      PII_SCORE_THRESHOLD       = tostring(var.pii_score_threshold)
      MAX_DOCUMENT_MB           = tostring(var.max_document_mb)
    }
  }

  depends_on = [aws_cloudwatch_log_group.intake]
}

resource "aws_lambda_function" "completion" {
  function_name    = "${local.name_prefix}-completion"
  role             = aws_iam_role.completion.arn
  runtime          = "python3.14"
  handler          = "services.aws_runtime.completion_handler.handler"
  filename         = var.lambda_zip_path
  source_code_hash = var.lambda_source_code_hash
  memory_size      = 1024
  timeout          = 900

  reserved_concurrent_executions = -1

  environment {
    variables = {
      STATE_TABLE               = aws_dynamodb_table.state.name
      TEXTRACT_SNS_TOPIC_ARN    = aws_sns_topic.textract_completion.arn
      TEXTRACT_PUBLISH_ROLE_ARN = aws_iam_role.textract_publish.arn
      BEDROCK_MODEL_ID          = var.bedrock_model_id
      PII_SCORE_THRESHOLD       = tostring(var.pii_score_threshold)
      MAX_DOCUMENT_MB           = tostring(var.max_document_mb)
    }
  }

  depends_on = [aws_cloudwatch_log_group.completion]
}

resource "aws_lambda_function" "api" {
  function_name    = "${local.name_prefix}-api"
  role             = aws_iam_role.api.arn
  runtime          = "python3.14"
  handler          = "services.api.lambda_handler.handler"
  filename         = var.lambda_zip_path
  source_code_hash = var.lambda_source_code_hash
  memory_size      = 512
  timeout          = 30

  reserved_concurrent_executions = -1

  environment {
    variables = {
      APP_ENV                   = var.environment
      AUTH_REQUIRED             = "true"
      DEMO_API_KEY              = var.demo_api_key
      DEMO_TENANT_ID            = "demo-tenant"
      AWS_PROCESSING_ENABLED    = "true"
      CLOUD_STATE_ENABLED       = "true"
      DOCUMENT_BUCKET           = aws_s3_bucket.documents.bucket
      STATE_TABLE               = aws_dynamodb_table.state.name
      DOCUMENT_KMS_KEY_ARN      = aws_kms_key.documents.arn
      CORS_ALLOWED_ORIGINS      = var.cors_allowed_origins_csv
      CORS_ALLOWED_ORIGIN_REGEX = var.cors_allowed_origin_regex
    }
  }

  depends_on = [aws_cloudwatch_log_group.api]
}

resource "aws_lambda_function_url" "api" {
  function_name      = aws_lambda_function.api.function_name
  authorization_type = "NONE"
}

resource "aws_lambda_event_source_mapping" "intake" {
  event_source_arn        = aws_sqs_queue.intake.arn
  function_name           = aws_lambda_function.intake.arn
  batch_size              = 1
  function_response_types = ["ReportBatchItemFailures"]

  scaling_config {
    maximum_concurrency = 5
  }
}

resource "aws_lambda_event_source_mapping" "completion" {
  event_source_arn        = aws_sqs_queue.completion.arn
  function_name           = aws_lambda_function.completion.arn
  batch_size              = 1
  function_response_types = ["ReportBatchItemFailures"]

  scaling_config {
    maximum_concurrency = 5
  }
}
