module "vpc" {
  source = "../../modules/vpc"

  project_name = var.project_name
  environment  = var.environment
  vpc_cidr     = var.vpc_cidr
}

module "s3" {
  source = "../../modules/s3"

  project_name = var.project_name
  environment  = var.environment

  bucket_names = {
    landing = "aws-regulated-data-platform-dev-landing-307248929437"
    raw     = "aws-regulated-data-platform-dev-raw-307248929437"
    trusted = "aws-regulated-data-platform-dev-trusted-307248929437"
    refined = "aws-regulated-data-platform-dev-refined-307248929437"
  }
}
