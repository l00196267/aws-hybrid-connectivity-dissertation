# Reproducibility

The project uses Terraform and a simulated Ubuntu strongSwan Customer Gateway to reproduce the AWS Site-to-Site VPN laboratory.

## Prerequisites

- AWS account
- AWS CLI
- Terraform
- Ubuntu Linux
- strongSwan
- Git

## Workflow

1. Clone the repository.
2. Configure AWS authentication.
3. Review Terraform variables.
4. Run `terraform init`.
5. Run `terraform fmt -check -recursive`.
6. Run `terraform validate`.
7. Review `terraform plan`.
8. Deploy the AWS infrastructure.
9. Configure the strongSwan Customer Gateway.
10. Validate both VPN tunnels.
11. Execute the experimental tests.
12. Collect evidence.
13. Decommission AWS resources when finished.

## Terraform Environment

Primary environment:

`05-terraform/environments/dissertation-lab/`

Reusable modules:

`05-terraform/modules/`

## Known Limitation

The project identified a reproducibility issue caused by resolving the Amazon Linux AMI through a mutable AWS SSM "latest" parameter.

The finding is documented in:

`10-evidence/operations/sprint-11/S11-008-terraform-reproducibility-finding-summary.txt`

Exact performance results may differ because of ISP, Internet path, AWS infrastructure and host conditions.
