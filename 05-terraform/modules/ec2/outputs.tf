output "instance_id" {
  description = "ID of the private EC2 test workload."
  value       = aws_instance.test.id
}

output "private_ip" {
  description = "Private IPv4 address of the EC2 test workload."
  value       = aws_instance.test.private_ip
}

output "availability_zone" {
  description = "Availability Zone of the EC2 test workload."
  value       = aws_instance.test.availability_zone
}
