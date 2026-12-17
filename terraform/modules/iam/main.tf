
resource "aws_iam_role" "lambda_execution" {
  name = "${var.project_name}-${var.environment}-ingestion-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })

  tags = {
    Name        = "${var.project_name}-${var.environment}-ingestion-lambda-role"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# Allows Lambda to publish logs to CloudWatch.
resource "aws_iam_role_policy_attachment" "lambda_basic_execution" {
  role = aws_iam_role.lambda_execution.name

  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# Restrict S3 access to the Landing and Raw buckets.
resource "aws_iam_role_policy" "lambda_s3_access" {
  name = "${var.project_name}-${var.environment}-lambda-s3-access"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "ReadLandingObjects"
        Effect = "Allow"

        Action = [
          "s3:GetObject"
        ]

        Resource = [
          "${var.landing_bucket_arn}/*"
        ]
      },
      {
        Sid    = "WriteRawObjects"
        Effect = "Allow"

        Action = [
          "s3:PutObject"
        ]

        Resource = [
          "${var.raw_bucket_arn}/*"
        ]
      }
    ]
  })
}

# Allows Lambda to consume messages from the ingestion queue.
resource "aws_iam_role_policy" "lambda_sqs_access" {
  name = "${var.project_name}-${var.environment}-lambda-sqs-access"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "ConsumeIngestionMessages"
        Effect = "Allow"

        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes"
        ]

        Resource = var.ingestion_queue_arn
      }
    ]
  })
}
