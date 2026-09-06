resource "aws_vpc" "this" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "${var.project_name}-${var.environment}-vpc"
  }
}

resource "aws_internet_gateway" "this" {
  vpc_id = aws_vpc.this.id

  tags = {
    Name = "${var.project_name}-${var.environment}-igw"
  }
}

resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.this.id
  cidr_block              = var.public_subnet_cidr
  availability_zone       = var.availability_zone
  map_public_ip_on_launch = false

  tags = {
    Name = "${var.project_name}-${var.environment}-public-subnet"
    Tier = "Public"
  }
}

resource "aws_subnet" "private" {
  vpc_id                  = aws_vpc.this.id
  cidr_block              = var.private_subnet_cidr
  availability_zone       = var.availability_zone
  map_public_ip_on_launch = false

  tags = {
    Name = "${var.project_name}-${var.environment}-private-subnet"
    Tier = "Private"
  }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.this.id

  tags = {
    Name = "${var.project_name}-${var.environment}-public-rt"
  }
}

resource "aws_route" "public_internet" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.this.id
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table" "private" {
  vpc_id = aws_vpc.this.id

  tags = {
    Name = "${var.project_name}-${var.environment}-private-rt"
  }
}

resource "aws_route_table_association" "private" {
  subnet_id      = aws_subnet.private.id
  route_table_id = aws_route_table.private.id
}

resource "aws_security_group" "baseline" {
  name        = "${var.project_name}-${var.environment}-baseline-sg"
  description = "Baseline security group for the dissertation laboratory."
  vpc_id      = aws_vpc.this.id

  tags = {
    Name = "${var.project_name}-${var.environment}-baseline-sg"
  }
}

resource "aws_vpc_security_group_ingress_rule" "icmp_from_on_premises" {
  security_group_id = aws_security_group.baseline.id
  description       = "Allow ICMP from the simulated on-premises network."

  cidr_ipv4   = var.on_premises_cidr
  ip_protocol = "icmp"
  from_port   = -1
  to_port     = -1

  tags = {
    Name = "${var.project_name}-${var.environment}-icmp-from-on-prem"
  }
}

resource "aws_vpc_security_group_egress_rule" "allow_all_ipv4" {
  security_group_id = aws_security_group.baseline.id
  description       = "Allow outbound IPv4 traffic."

  cidr_ipv4   = "0.0.0.0/0"
  ip_protocol = "-1"

  tags = {
    Name = "${var.project_name}-${var.environment}-allow-all-egress"
  }
}

resource "aws_vpc_security_group_ingress_rule" "ssh_from_on_premises" {
  security_group_id = aws_security_group.baseline.id
  description       = "Allow SSH from the simulated on-premises network."

  cidr_ipv4   = var.on_premises_cidr
  ip_protocol = "tcp"
  from_port   = 22
  to_port     = 22

  tags = {
    Name = "${var.project_name}-${var.environment}-ssh-from-on-prem"
  }
}

resource "aws_vpc_security_group_ingress_rule" "iperf_tcp_from_on_premises" {
  security_group_id = aws_security_group.baseline.id
  description       = "Allow iperf3 TCP control traffic from the simulated on-premises network."

  cidr_ipv4   = var.on_premises_cidr
  ip_protocol = "tcp"
  from_port   = 5201
  to_port     = 5201
}

resource "aws_vpc_security_group_ingress_rule" "iperf_udp_from_on_premises" {
  security_group_id = aws_security_group.baseline.id
  description       = "Allow iperf3 UDP performance-test traffic from the simulated on-premises network."

  cidr_ipv4   = var.on_premises_cidr
  ip_protocol = "udp"
  from_port   = 5201
  to_port     = 5201
}

resource "aws_vpc_endpoint" "s3" {
  vpc_id            = aws_vpc.this.id
  service_name      = "com.amazonaws.eu-west-1.s3"
  vpc_endpoint_type = "Gateway"

  route_table_ids = [
    aws_route_table.private.id
  ]

  tags = {
    Name = "${var.project_name}-${var.environment}-s3-endpoint"
    Role = "Private-Package-Repository-Access"
  }
}
