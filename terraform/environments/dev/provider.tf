provider "aws" {
  region  = "us-east-1"
  profile = "terraform-bootstrap"

  default_tags {
    tags = {
      Project     = "aws-regulated-data-platform"
      Environment = "dev"
      ManagedBy   = "Terraform"
      Owner       = "PlatformEngineering"
    }
  }
}
