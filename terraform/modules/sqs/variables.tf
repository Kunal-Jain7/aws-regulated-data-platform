variable "project_name" {
  description = "Name of the project"
  type        = string
}

variable "environment" {
  description = "Environment for creating the resources"
  type        = string
}

variable "landing_bucket_arn" {
  description = "ARN of the S3 landing bucket allowed to publish events"
  type        = string
}
