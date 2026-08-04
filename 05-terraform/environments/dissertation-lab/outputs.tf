output "authenticated_account_id" {
  description = "AWS account used by Terraform."
  value       = data.aws_caller_identity.current.account_id
  sensitive   = true
}

output "deployment_region" {
  description = "AWS Region used by Terraform."
  value       = data.aws_region.current.region
}

