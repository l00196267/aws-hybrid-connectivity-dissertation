# AWS Lab Environment

This directory documents the AWS side of the hybrid connectivity
prototype.

## AWS components

The prototype uses AWS services including:

- Amazon VPC;
- private subnet networking;
- Amazon EC2;
- AWS Site-to-Site VPN;
- Virtual Private Gateway;
- Customer Gateway;
- route tables;
- security groups;
- CloudWatch;
- VPC Flow Logs;
- Cost Explorer.

## Infrastructure provisioning

AWS resources are primarily defined through Terraform:

`05-terraform/`

## Experimental evidence

AWS evidence is retained under:

`10-evidence/`

Relevant evidence categories include:

- connectivity;
- monitoring;
- operations;
- performance;
- security;
- Terraform.

## Security

Resource identifiers and configuration evidence are reviewed before
publication.

Credentials, pre-shared VPN keys, private SSH keys and Terraform state
must not be committed.
