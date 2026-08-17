module "vpn" {
  source = "../../modules/vpn"

  project_name               = "hybrid-vpn"
  environment                = "dissertation-lab"
  vpc_id                     = module.vpc.vpc_id
  private_route_table_id     = module.vpc.private_route_table_id
  customer_gateway_public_ip = var.customer_gateway_public_ip
  on_premises_cidr           = "192.168.200.0/24"
  customer_gateway_bgp_asn   = 65000
}
