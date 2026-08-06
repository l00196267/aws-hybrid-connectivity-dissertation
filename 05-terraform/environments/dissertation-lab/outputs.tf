output "authenticated_account_id" {
  description = "AWS account used by Terraform."
  value       = data.aws_caller_identity.current.account_id
  sensitive   = true
}

output "deployment_region" {
  description = "AWS Region used by Terraform."
  value       = data.aws_region.current.region
}

output "vpc_id" {
  description = "ID of the dissertation VPC."
  value       = module.vpc.vpc_id
}

output "public_subnet_id" {
  description = "ID of the public subnet."
  value       = module.vpc.public_subnet_id
}

output "private_subnet_id" {
  description = "ID of the private subnet."
  value       = module.vpc.private_subnet_id
}

output "public_route_table_id" {
  description = "ID of the public route table."
  value       = module.vpc.public_route_table_id
}

output "private_route_table_id" {
  description = "ID of the private route table."
  value       = module.vpc.private_route_table_id
}

output "internet_gateway_id" {
  description = "ID of the Internet Gateway."
  value       = module.vpc.internet_gateway_id
}

output "baseline_security_group_id" {
  description = "ID of the baseline security group."
  value       = module.vpc.baseline_security_group_id
}
