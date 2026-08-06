variable "project_name" {
  description = "Project name used for resource naming and tags."
  type        = string
}

variable "environment" {
  description = "Deployment environment."
  type        = string
}

variable "vpc_cidr" {
  description = "IPv4 CIDR block assigned to the VPC."
  type        = string
}

variable "public_subnet_cidr" {
  description = "IPv4 CIDR block assigned to the public subnet."
  type        = string
}

variable "private_subnet_cidr" {
  description = "IPv4 CIDR block assigned to the private subnet."
  type        = string
}

variable "availability_zone" {
  description = "Availability Zone used by the initial laboratory subnets."
  type        = string
}

variable "on_premises_cidr" {
  description = "Simulated on-premises VMware network."
  type        = string
}