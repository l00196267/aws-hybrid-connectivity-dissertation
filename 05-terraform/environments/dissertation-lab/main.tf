data "aws_caller_identity" "current" {}

data "aws_region" "current" {}

module "vpc" {
  source = "../../modules/vpc"

  project_name        = "hybrid-vpn"
  environment         = "dissertation-lab"
  vpc_cidr            = "10.10.0.0/16"
  public_subnet_cidr  = "10.10.1.0/24"
  private_subnet_cidr = "10.10.2.0/24"
  availability_zone   = "eu-west-1a"
  on_premises_cidr    = "192.168.200.0/24"
}
