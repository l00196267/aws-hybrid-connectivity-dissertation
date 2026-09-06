resource "aws_customer_gateway" "this" {
  bgp_asn    = var.customer_gateway_bgp_asn
  ip_address = var.customer_gateway_public_ip
  type       = "ipsec.1"

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-customer-gateway"
    Role = "Simulated-On-Premises-Customer-Gateway"
  }
}

resource "aws_vpn_gateway" "this" {
  vpc_id = var.vpc_id

  tags = {
    Name = "${var.project_name}-${var.environment}-vgw"
  }
}

resource "aws_vpn_connection" "this" {
  customer_gateway_id = aws_customer_gateway.this.id
  vpn_gateway_id      = aws_vpn_gateway.this.id
  type                = "ipsec.1"

  static_routes_only = true

  tags = {
    Name = "${var.project_name}-${var.environment}-site-to-site-vpn"
  }
}

resource "aws_vpn_connection_route" "on_premises" {
  destination_cidr_block = var.on_premises_cidr
  vpn_connection_id      = aws_vpn_connection.this.id
}

resource "aws_route" "on_premises_via_vgw" {
  route_table_id         = var.private_route_table_id
  destination_cidr_block = var.on_premises_cidr
  gateway_id             = aws_vpn_gateway.this.id
}
