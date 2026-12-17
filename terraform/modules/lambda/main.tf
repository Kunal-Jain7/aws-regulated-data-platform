# Package the existing Python handler.
data "archive_file" "lambda_package" {
  type        = "zip"
  source_file = var.source_file_path
  output_path = "${path.module}/package/ingestion.zip"
}

# Create the ingestion Lambda function.
resource "aws_lambda_function" "ingestion" {
  function_name = "${var.project_name}-${var.environment}-ingestion"
  description   = "Validates SAP CSV files and routes records to Raw or Quarantine."

  role    = var.lambda_execution_role_arn
  runtime = "python3.13"
  handler = "handler.lambda_handler"

  filename         = data.archive_file.lambda_package.output_path
  source_code_hash = data.archive_file.lambda_package.output_base64sha256

  memory_size   = 256
  timeout       = 60
  architectures = ["x86_64"]

  environment {
    variables = {
      RAW_BUCKET = var.raw_bucket_name
    }
  }

  tags = {
    Name        = "${var.project_name}-${var.environment}-ingestion"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# Connect the SQS queue to Lambda.
resource "aws_lambda_event_source_mapping" "ingestion_sqs" {
  event_source_arn = var.ingestion_queue_arn
  function_name    = aws_lambda_function.ingestion.arn

  batch_size                         = 5
  maximum_batching_window_in_seconds = 5
  function_response_types            = ["ReportBatchItemFailures"]

  enabled = true
}
