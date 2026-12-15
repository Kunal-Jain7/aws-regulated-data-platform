variable "project_name" {
  description = "Name of the regulated data platform"
  type        = string
  default     = "aws-regulated-data-platform"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  default     = "us-east-1"
}

variable "vpc_cidr" {
  description = "CIDR range of the DEV VPC"
  type        = string
  default     = "10.20.0.0/16"
}
