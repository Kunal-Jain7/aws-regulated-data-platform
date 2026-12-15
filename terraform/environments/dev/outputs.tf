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
