output "ingestion_queue_arn" {
  description = "ARN of the main ingestion SQS queue"
  value       = aws_sqs_queue.ingestion.arn
}

output "ingestion_queue_url" {
  description = "URL of the main ingestion SQS queue"
  value       = aws_sqs_queue.ingestion.id
}

output "ingestion_dlq_arn" {
  description = "ARN of the dlq ingestion SQS queue"
  value       = aws_sqs_queue.ingestion_dlq.arn
}

output "ingestion_dlq_url" {
  description = "URL of the DLQ ingestion SQS queue"
  value       = aws_sqs_queue.ingestion_dlq.id
}
