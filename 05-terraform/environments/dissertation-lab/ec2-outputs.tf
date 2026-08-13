output "test_instance_id" {
  description = "ID of the private AWS test workload."
  value       = module.ec2.instance_id
}

output "test_instance_private_ip" {
  description = "Private IPv4 address of the AWS test workload."
  value       = module.ec2.private_ip
}

output "test_instance_availability_zone" {
  description = "Availability Zone of the AWS test workload."
  value       = module.ec2.availability_zone
}
