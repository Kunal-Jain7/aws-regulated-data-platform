variable "project_name" {
  description = "Project Name"
  type        = string
}

variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "landing_bucket_arn" {
  description = "ARN of the Landing S3 bucket"
  type        = string
}

variable "raw_bucket_arn" {
  description = "ARN of the RAW S3 bucket"
  type        = string
}

variable "ingestion_queue_arn" {
  description = "ARN of the SQS ingestion queue"
  type        = string
}
