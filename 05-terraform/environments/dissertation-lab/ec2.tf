module "ec2" {
  source = "../../modules/ec2"

  project_name      = "hybrid-vpn"
  environment       = "dissertation-lab"
  subnet_id         = module.vpc.private_subnet_id
  security_group_id = module.vpc.baseline_security_group_id
  instance_type     = "t3.micro"
  ssh_public_key    = file("${path.root}/../../../.local-secrets/dissertation-ec2.pub")
}
