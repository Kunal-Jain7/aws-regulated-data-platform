
output "lambda_execution_role_arn" {
  description = "IAM role ARN for the ingestion Lambda"
  value       = aws_iam_role.lambda_execution.arn
}

output "lambda_execution_role_name" {
  description = "IAM role name for the ingestion Lambda"
  value       = aws_iam_role.lambda_execution.name
}
