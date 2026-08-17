output "customer_gateway_id" {
  description = "AWS Customer Gateway resource identifier."
  value       = aws_customer_gateway.this.id
}

output "virtual_private_gateway_id" {
  description = "Virtual Private Gateway identifier."
  value       = aws_vpn_gateway.this.id
}

output "vpn_connection_id" {
  description = "AWS Site-to-Site VPN connection identifier."
  value       = aws_vpn_connection.this.id
}

output "tunnel1_address" {
  description = "Public AWS endpoint for VPN tunnel 1."
  value       = aws_vpn_connection.this.tunnel1_address
}

output "tunnel2_address" {
  description = "Public AWS endpoint for VPN tunnel 2."
  value       = aws_vpn_connection.this.tunnel2_address
}
