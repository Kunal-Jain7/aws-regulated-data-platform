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

module "iam" {
  source = "../../modules/iam"

  project_name = var.project_name
  environment  = var.environment

  landing_bucket_arn  = module.s3.bucket_arns["landing"]
  raw_bucket_arn      = module.s3.bucket_arns["raw"]
  ingestion_queue_arn = module.sqs.ingestion_queue_arn
}

module "sqs" {
  source = "../../modules/sqs"

  project_name = var.project_name
  environment  = var.environment

  landing_bucket_arn = module.s3.bucket_arns["landing"]
}

module "lambda" {
  source = "../../modules/lambda"

  project_name = var.project_name
  environment  = var.environment

  lambda_execution_role_arn = module.iam.lambda_execution_role_arn
  raw_bucket_name           = module.s3.bucket_names["raw"]
  ingestion_queue_arn       = module.sqs.ingestion_queue_arn

  source_file_path = "${path.root}/../../../ingestion/lambda/handler.py"

  depends_on = [module.iam]
}
