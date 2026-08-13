resource "aws_sqs_queue" "intake_dlq" {
  name                      = "${local.name_prefix}-intake-dlq"
  message_retention_seconds = 1209600
  kms_master_key_id         = "alias/aws/sqs"
}

resource "aws_sqs_queue" "intake" {
  name                       = "${local.name_prefix}-intake"
  visibility_timeout_seconds = 180
  message_retention_seconds  = 345600
  kms_master_key_id          = "alias/aws/sqs"
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.intake_dlq.arn
    maxReceiveCount     = 4
  })
}

resource "aws_sqs_queue" "completion_dlq" {
  name                      = "${local.name_prefix}-completion-dlq"
  message_retention_seconds = 1209600
  kms_master_key_id         = "alias/aws/sqs"
}

resource "aws_sqs_queue" "completion" {
  name                       = "${local.name_prefix}-completion"
  visibility_timeout_seconds = 900
  message_retention_seconds  = 345600
  kms_master_key_id          = "alias/aws/sqs"
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.completion_dlq.arn
    maxReceiveCount     = 4
  })
}

resource "aws_sns_topic" "textract_completion" {
  name = "${local.name_prefix}-textract-completion"
}

data "aws_iam_policy_document" "intake_queue" {
  statement {
    sid    = "AllowDocumentBucketOnly"
    effect = "Allow"
    principals {
      type        = "Service"
      identifiers = ["s3.amazonaws.com"]
    }
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.intake.arn]
    condition {
      test     = "ArnEquals"
      variable = "aws:SourceArn"
      values   = [aws_s3_bucket.documents.arn]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [data.aws_caller_identity.current.account_id]
    }
  }
}

resource "aws_sqs_queue_policy" "intake" {
  queue_url = aws_sqs_queue.intake.id
  policy    = data.aws_iam_policy_document.intake_queue.json
}

data "aws_iam_policy_document" "completion_queue" {
  statement {
    sid    = "AllowTextractTopicOnly"
    effect = "Allow"
    principals {
      type        = "Service"
      identifiers = ["sns.amazonaws.com"]
    }
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.completion.arn]
    condition {
      test     = "ArnEquals"
      variable = "aws:SourceArn"
      values   = [aws_sns_topic.textract_completion.arn]
    }
  }
}

resource "aws_sqs_queue_policy" "completion" {
  queue_url = aws_sqs_queue.completion.id
  policy    = data.aws_iam_policy_document.completion_queue.json
}

resource "aws_sns_topic_subscription" "completion_queue" {
  topic_arn            = aws_sns_topic.textract_completion.arn
  protocol             = "sqs"
  endpoint             = aws_sqs_queue.completion.arn
  raw_message_delivery = true
}

resource "aws_s3_bucket_notification" "intake" {
  bucket = aws_s3_bucket.documents.id

  queue {
    queue_arn     = aws_sqs_queue.intake.arn
    events        = ["s3:ObjectCreated:*"]
    filter_prefix = "tenants/"
    filter_suffix = ".pdf"
  }

  depends_on = [aws_sqs_queue_policy.intake]
}
