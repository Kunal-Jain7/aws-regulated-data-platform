terraform {
  backend "s3" {
    bucket       = "devops-mlops-platform-tfstate-307248929437"
    key          = "regulated-data-platform/dev/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
