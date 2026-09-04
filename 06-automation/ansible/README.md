# Ansible Customer Gateway Automation

This directory contains Ansible automation for the VMware-hosted Ubuntu
Customer Gateway used in the hybrid connectivity prototype.

## Purpose

Terraform provisions the AWS infrastructure.

Ansible provides operating-system configuration and operational
validation for the simulated on-premises Customer Gateway.

The separation allows infrastructure provisioning and host
configuration to be independently reproduced and evaluated.

## Current Structure

ansible/
  inventory/
    hosts.yml.example

  playbooks/
    validate-customer-gateway.yml

## Validation Playbook

The validation playbook checks:

- Ubuntu operating-system information
- IPv4 forwarding
- network interfaces
- Linux routing
- strongSwan status
- IPsec/XFRM state
- IPsec/XFRM policy

## Inventory

The committed inventory is documentation-only.

Create a local inventory when running the playbook.

Real credentials, private keys and VPN pre-shared keys must never be
stored in this directory.

## Running

Example:

    ansible-playbook -i inventory/hosts.yml playbooks/validate-customer-gateway.yml

## Security

Do not commit:

- VPN pre-shared keys
- SSH private keys
- AWS credentials
- passwords
- real secret files

Sensitive configuration remains outside version control.
