variable "project_name" {
  description = "Project name used for naming AWS VPN resources."
  type        = string
}

variable "environment" {
  description = "Deployment environment."
  type        = string
}

variable "vpc_id" {
  description = "VPC to which the Virtual Private Gateway is attached."
  type        = string
}

variable "private_route_table_id" {
  description = "Private route table requiring hybrid connectivity."
  type        = string
}

variable "customer_gateway_public_ip" {
  description = "Static public IPv4 address representing the customer gateway NAT device."
  type        = string
  sensitive   = true
}

variable "on_premises_cidr" {
  description = "CIDR of the simulated on-premises network."
  type        = string
}

variable "customer_gateway_bgp_asn" {
  description = "Private ASN associated with the Customer Gateway resource."
  type        = number
  default     = 65000
}
