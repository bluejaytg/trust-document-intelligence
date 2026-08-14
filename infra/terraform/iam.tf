data "aws_iam_policy_document" "lambda_trust" {
  statement {
    effect = "Allow"
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
    actions = ["sts:AssumeRole"]
  }
}

data "aws_iam_policy_document" "textract_trust" {
  statement {
    effect = "Allow"
    principals {
      type        = "Service"
      identifiers = ["textract.amazonaws.com"]
    }
    actions = ["sts:AssumeRole"]
    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [data.aws_caller_identity.current.account_id]
    }
  }
}

resource "aws_iam_role" "textract_publish" {
  name               = "${local.name_prefix}-textract-publish"
  assume_role_policy = data.aws_iam_policy_document.textract_trust.json
}

data "aws_iam_policy_document" "textract_publish" {
  statement {
    actions   = ["sns:Publish"]
    resources = [aws_sns_topic.textract_completion.arn]
  }
}

resource "aws_iam_role_policy" "textract_publish" {
  role   = aws_iam_role.textract_publish.id
  policy = data.aws_iam_policy_document.textract_publish.json
}

resource "aws_iam_role" "intake" {
  name               = "${local.name_prefix}-intake"
  assume_role_policy = data.aws_iam_policy_document.lambda_trust.json
}

resource "aws_iam_role" "completion" {
  name               = "${local.name_prefix}-completion"
  assume_role_policy = data.aws_iam_policy_document.lambda_trust.json
}

resource "aws_iam_role" "api" {
  name               = "${local.name_prefix}-api"
  assume_role_policy = data.aws_iam_policy_document.lambda_trust.json
}

data "aws_iam_policy_document" "intake_runtime" {
  statement {
    sid       = "ConsumeOnlyIntakeQueue"
    actions   = ["sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:GetQueueAttributes"]
    resources = [aws_sqs_queue.intake.arn]
  }

  statement {
    sid       = "ReadOnlyUploadedDocuments"
    actions   = ["s3:GetObject"]
    resources = ["${aws_s3_bucket.documents.arn}/tenants/*"]
  }

  statement {
    sid       = "DecryptDocuments"
    actions   = ["kms:Decrypt", "kms:DescribeKey"]
    resources = [aws_kms_key.documents.arn]
  }

  statement {
    sid       = "StartTextractOnly"
    actions   = ["textract:StartDocumentAnalysis"]
    resources = ["*"]
  }

  statement {
    sid       = "PassOnlyTextractPublishRole"
    actions   = ["iam:PassRole"]
    resources = [aws_iam_role.textract_publish.arn]
    condition {
      test     = "StringEquals"
      variable = "iam:PassedToService"
      values   = ["textract.amazonaws.com"]
    }
  }

  statement {
    sid = "DocumentStateOnly"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:PutItem",
      "dynamodb:UpdateItem",
    ]
    resources = [aws_dynamodb_table.state.arn]
  }

  statement {
    sid       = "WriteOwnLogs"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.intake.arn}:*"]
  }
}

resource "aws_iam_role_policy" "intake_runtime" {
  role   = aws_iam_role.intake.id
  policy = data.aws_iam_policy_document.intake_runtime.json
}

data "aws_iam_policy_document" "completion_runtime" {
  statement {
    sid       = "ConsumeOnlyCompletionQueue"
    actions   = ["sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:GetQueueAttributes"]
    resources = [aws_sqs_queue.completion.arn]
  }

  statement {
    sid       = "ReadTextractResultsOnly"
    actions   = ["textract:GetDocumentAnalysis"]
    resources = ["*"]
  }

  statement {
    sid       = "DetectPiiOnly"
    actions   = ["comprehend:DetectPiiEntities"]
    resources = ["*"]
  }

  statement {
    sid       = "InvokeConfiguredBedrockResourcesOnly"
    actions   = ["bedrock:InvokeModel", "bedrock:GetInferenceProfile"]
    resources = local.bedrock_invoke_resources
  }

  statement {
    sid = "DocumentStateAndJobIndex"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:PutItem",
      "dynamodb:UpdateItem",
      "dynamodb:Query",
    ]
    resources = [
      aws_dynamodb_table.state.arn,
      "${aws_dynamodb_table.state.arn}/index/gsi1",
    ]
  }

  statement {
    sid       = "DecryptStateTableThroughDynamoDB"
    actions   = ["kms:Decrypt", "kms:DescribeKey"]
    resources = [aws_kms_key.documents.arn]

    condition {
      test     = "StringEquals"
      variable = "kms:ViaService"
      values   = ["dynamodb.${data.aws_region.current.name}.amazonaws.com"]
    }
  }

  statement {
    sid       = "WriteOwnLogs"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.completion.arn}:*"]
  }
}

resource "aws_iam_role_policy" "completion_runtime" {
  role   = aws_iam_role.completion.id
  policy = data.aws_iam_policy_document.completion_runtime.json
}

data "aws_iam_policy_document" "api_runtime" {
  statement {
    sid = "ReadWriteTenantState"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:PutItem",
      "dynamodb:UpdateItem",
      "dynamodb:Query",
    ]
    resources = [aws_dynamodb_table.state.arn]
  }

  statement {
    sid       = "PresignedDocumentUpload"
    actions   = ["s3:PutObject"]
    resources = ["${aws_s3_bucket.documents.arn}/tenants/*"]
  }

  statement {
    sid       = "EncryptUploadedDocumentsThroughS3"
    actions   = ["kms:GenerateDataKey", "kms:DescribeKey"]
    resources = [aws_kms_key.documents.arn]

    condition {
      test     = "StringEquals"
      variable = "kms:ViaService"
      values   = ["s3.${data.aws_region.current.name}.amazonaws.com"]
    }
  }

  statement {
    sid       = "DecryptStateTableThroughDynamoDB"
    actions   = ["kms:Decrypt", "kms:DescribeKey"]
    resources = [aws_kms_key.documents.arn]

    condition {
      test     = "StringEquals"
      variable = "kms:ViaService"
      values   = ["dynamodb.${data.aws_region.current.name}.amazonaws.com"]
    }
  }

  statement {
    sid       = "WriteOwnLogs"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.api.arn}:*"]
  }
}

resource "aws_iam_role_policy" "api_runtime" {
  role   = aws_iam_role.api.id
  policy = data.aws_iam_policy_document.api_runtime.json
}
