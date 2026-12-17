output "project_name" {
  description = "Project Identifiers"
  value       = var.project_name
}

output "environment" {
  description = "Current Deployment environment"
  value       = var.environment
}

output "aws_region" {
  description = "Aws Deployment region"
  value       = var.aws_region
}

output "vpc_id" {
  description = "DEV VPC ID "
  value       = module.vpc.vpc_id
}

output "public_subnet_ids" {
  description = "DEV public subnets IDs"
  value       = module.vpc.public_subnet_ids
}

output "private_subnet_ids" {
  description = "DEV private subnet IDs"
  value       = module.vpc.private_subnet_ids
}

output "availability_zones" {
  description = "Availability zones used by VPC"
  value       = module.vpc.availability_zones
}

output "data_lake_bucket_names" {
  description = "Names of all the DEV data lake buckets"
  value       = module.s3.bucket_names
}

output "data_lake_bucket_arns" {
  description = "ARN's of the DEV data lake buckets"
  value       = module.s3.bucket_arns
}

output "lambda_execution_role_arn" {
  description = "IAM execution role ARN for ingestion Lambda"
  value       = module.iam.lambda_execution_role_arn
}

output "lambda_execution_role_name" {
  description = "IAM execution role name for ingestion Lambda"
  value       = module.iam.lambda_execution_role_name
}

output "ingestion_queue_arn" {
  description = "Main ingestion SQS queue ARN"
  value       = module.sqs.ingestion_queue_arn
}

output "ingestion_queue_url" {
  description = "Main ingestion SQS queue URL"
  value       = module.sqs.ingestion_queue_url
}

output "ingestion_dlq_arn" {
  description = "Ingestion Dead Letter Queue ARN"
  value       = module.sqs.ingestion_dlq_arn
}

output "lambda_function_name" {
  description = "Ingestion Lambda function name"
  value       = module.lambda.lambda_function_name
}

output "lambda_function_arn" {
  description = "Ingestion Lambda function ARN"
  value       = module.lambda.lambda_function_arn
}
