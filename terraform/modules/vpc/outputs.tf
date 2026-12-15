output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.this.id
}

output "public_subnet_ids" {
  description = "ID's of the public subnet"
  value       = aws_subnet.public[*].id
}

output "private_subnet_ids" {
  description = "ID's of the private subnet"
  value       = aws_subnet.private[*].id
}

output "availability_zones" {
  description = "Availability zones used by the VPC"
  value       = slice(data.aws_availability_zones.available.names, 0, 2)
}
