variable "project_name" {
  type = string
}

variable "environment" {
  type = string
}

variable "bucket_names" {
  description = "Map of data lake zones to globally unique bucket names"
  type        = map(string)

  validation {
    condition     = length(var.bucket_names) == 4
    error_message = "Exactl four data lake buckets ust be configured."
  }
}
