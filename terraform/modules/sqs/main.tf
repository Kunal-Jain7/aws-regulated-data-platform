# Dead Letter Queue
resource "aws_sqs_queue" "ingestion_dlq" {
  name                      = "${var.project_name}-${var.environment}-ingestion-dlq"
  message_retention_seconds = 1209600
  sqs_managed_sse_enabled   = true

  tags = {
    Name        = "${var.project_name}-${var.environment}-ingestion-dlq"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# Main ingestion queue
resource "aws_sqs_queue" "ingestion" {
  name                       = "${var.project_name}-${var.environment}-ingestion"
  visibility_timeout_seconds = 390
  message_retention_seconds  = 345600
  receive_wait_time_seconds  = 20
  sqs_managed_sse_enabled    = true

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.ingestion_dlq.arn
    maxReceiveCount     = 5
  })

  tags = {
    Name        = "${var.project_name}-${var.environment}-ingestion"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# Allow only the Landing bucket to send messages to the main queue.
resource "aws_sqs_queue_policy" "allow_landing_bucket" {
  queue_url = aws_sqs_queue.ingestion.id

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "AllowLandingBucketNotifications"
        Effect = "Allow"

        Principal = {
          Service = "s3.amazonaws.com"
        }

        Action = "sqs:SendMessage"

        Resource = aws_sqs_queue.ingestion.arn

        Condition = {
          ArnEquals = {
            "aws:SourceArn" = var.landing_bucket_arn
          }

          StringEquals = {
            "aws:SourceAccount" = data.aws_caller_identity.current.account_id
          }
        }
      }
    ]
  })
}


data "aws_caller_identity" "current" {}
