variable "project_name" {
  description = "Project name used for resource naming and tags."
  type        = string
}

variable "environment" {
  description = "Deployment environment."
  type        = string
}

variable "subnet_id" {
  description = "Private subnet used by the dissertation EC2 test workload."
  type        = string
}

variable "security_group_id" {
  description = "Security group assigned to the dissertation EC2 test workload."
  type        = string
}

variable "instance_type" {
  description = "EC2 instance type used for the dissertation test workload."
  type        = string
  default     = "t3.micro"
}

variable "ssh_public_key" {
  description = "SSH public key used by the dissertation test workload."
  type        = string
}
