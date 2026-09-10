# Dissertation Laboratory Terraform Environment

I use this directory as the root Terraform configuration for my AWS hybrid connectivity dissertation laboratory.

## Remote State

I store Terraform state in an encrypted and versioned Amazon S3 backend.

- State key: `dissertation-lab/terraform.tfstate`
- Region: `eu-west-1`
- Locking: native S3 lock file

I do not publish account-specific backend identifiers or sensitive state content in dissertation documentation.

## Authentication

Terraform uses my authenticated AWS CLI session.

I do not commit access keys, passwords, state files, secret values or VPN pre-shared keys to Git.

## Implemented Scope

The current root environment calls the VPC module, the private EC2 module and the Site-to-Site VPN module.

Through those modules, I define the AWS network foundation, private EC2 test host, AWS Customer Gateway representation, Virtual Private Gateway and the routing required between AWS and the simulated on-premises CIDR.

I use static routing for the experimentally evaluated VPN architecture.

## Monitoring Boundary

Monitoring that I configured or observed during the experimental work is documented separately.

I do not claim that the reserved Terraform monitoring module currently provisions the complete monitoring environment.

## Validation and Change Control

Before I change AWS infrastructure, I separate configuration review, Terraform formatting and validation, plan review, explicit apply approval, post-change validation and evidence capture.

This separation helps me preserve reproducibility and prevents a documentation change from implicitly becoming an infrastructure change.
