output "bucket_names" {
  description = "Data lake bucket names"
  value = {
    for zone, bucket in aws_s3_bucket.data_lake :
    zone => bucket.bucket
  }
}

output "bucket_arns" {
  description = "Data lake bucket arns"
  value = {
    for zone, bucket in aws_s3_bucket.data_lake :
    zone => bucket.arn
  }
}
