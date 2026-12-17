output "lambda_function_name" {
  description = "Ingestion Lambda function Name"
  value       = aws_lambda_function.ingestion.function_name
}

output "lambda_function_arn" {
  description = "Name of the ingestion Lambda function"
  value       = aws_lambda_function.ingestion.arn
}

output "lambda_event_source_mapping_uuid" {
  description = "SQS event source mapping UUID"
  value       = aws_lambda_event_source_mapping.ingestion_sqs.uuid
}
