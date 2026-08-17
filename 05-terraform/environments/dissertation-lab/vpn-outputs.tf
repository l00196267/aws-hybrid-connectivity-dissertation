output "customer_gateway_id" {
  description = "AWS Customer Gateway resource used by the dissertation VPN."
  value       = module.vpn.customer_gateway_id
}

output "virtual_private_gateway_id" {
  description = "AWS Virtual Private Gateway attached to the dissertation VPC."
  value       = module.vpn.virtual_private_gateway_id
}

output "vpn_connection_id" {
  description = "AWS Site-to-Site VPN connection."
  value       = module.vpn.vpn_connection_id
}

output "vpn_tunnel1_endpoint" {
  description = "AWS endpoint for VPN tunnel 1."
  value       = module.vpn.tunnel1_address
}

output "vpn_tunnel2_endpoint" {
  description = "AWS endpoint for VPN tunnel 2."
  value       = module.vpn.tunnel2_address
}
