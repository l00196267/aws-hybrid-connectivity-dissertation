# Terraform Infrastructure

I use Terraform as the Infrastructure as Code layer for the AWS side of my hybrid connectivity laboratory.

## Implemented Structure

The main Terraform structure is:

- `environments/dissertation-lab/` - root laboratory environment;
- `modules/vpc/` - reusable VPC and network foundation;
- `modules/ec2/` - private EC2 test-host resources;
- `modules/vpn/` - AWS Site-to-Site VPN resources;
- `modules/monitoring/` - reserved location for reusable monitoring configuration.

The current laboratory root configuration calls the VPC, EC2 and VPN modules.

## Monitoring Boundary

The presence of `modules/monitoring/` does not mean that I provisioned all monitoring resources through Terraform.

Monitoring used during the experimental work includes AWS VPN telemetry, CloudWatch VPN logging, VPC Flow Logs and billing-related monitoring, with evidence retained separately under `10-evidence/`.

Before adding monitoring resources to Terraform, I will inventory the existing AWS configuration so that I do not duplicate resources or change the experimental environment without a clear research purpose.

## Validation

I validate Terraform locally and through the GitHub Actions dissertation quality gate.

Typical local validation includes:

```text
terraform fmt -check -recursive 05-terraform
terraform init -backend=false
terraform validate
```

I review any infrastructure-changing Terraform plan separately before an apply.

## Reproducibility

Terraform gives me a repeatable description of the AWS infrastructure, but exact reproduction also depends on external cloud inputs and versioned dependencies.

I therefore record reproducibility findings rather than claiming that every cloud resource will reproduce with identical runtime identifiers.

One reproducibility issue I investigated was mutable AMI resolution through an AWS Systems Manager `latest` parameter.

## Security

I do not publish Terraform state, sensitive plan files, private `.tfvars`, AWS credentials or VPN pre-shared keys.

I retain publication-safe implementation and test evidence separately under `../10-evidence/`.
