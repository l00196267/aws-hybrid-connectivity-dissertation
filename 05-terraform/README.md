# Terraform Infrastructure

This directory contains the Infrastructure as Code used to build and validate the AWS side of the dissertation laboratory.

## Structure

- `environments/dissertation-lab/` — primary Terraform environment.
- `modules/vpc/` — reusable VPC and network foundation.
- `modules/ec2/` — private EC2 test workload resources.
- `modules/vpn/` — AWS Site-to-Site VPN resources.
- `modules/monitoring/` — monitoring resources used in the evaluation.

## Validation

Terraform is validated locally and through the GitHub Actions dissertation quality gate.

```text
terraform fmt -check -recursive 05-terraform
terraform init -backend=false
terraform validate
```

## Reproducibility

Terraform supports repeatable infrastructure deployment, but the dissertation also records where cloud inputs can reduce exact reproducibility.

One observed example was mutable AMI resolution through an AWS SSM `latest` parameter.

## Security

The repository must not contain Terraform state, sensitive plan files, private `.tfvars`, AWS credentials or VPN pre-shared keys.

Publication-safe evidence is retained separately under `../10-evidence/`.
