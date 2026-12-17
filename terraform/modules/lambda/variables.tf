variable "project_name" {
  description = "Name of the Project"
  type        = string
}

variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "lambda_execution_role_arn" {
  description = "IAM execution role ARN"
  type        = string
}

variable "raw_bucket_name" {
  description = "Raw S3 bucket name"
  type        = string
}

variable "ingestion_queue_arn" {
  description = "SQS ingestion queue ARN"
  type        = string
}

variable "source_file_path" {
  description = "Path to the Python Lambda handler"
  type        = string
}
