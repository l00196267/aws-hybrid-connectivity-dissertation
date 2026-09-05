variable "aws_region" {
  description = "AWS Region used for the dissertation laboratory."
  type        = string
  default     = "eu-west-1"
}

variable "customer_gateway_public_ip" {
  description = "Public IPv4 address representing the simulated on-premises Customer Gateway."
  type        = string
  sensitive   = true
}

variable "ssh_public_key_path" {
  description = "Path to the local SSH public key used by the dissertation EC2 test workload."
  type        = string
}
