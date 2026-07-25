# Evidence Repository

This directory stores evidence collected during the design, implementation, testing and evaluation of the AWS Site-to-Site VPN environment.

## Evidence Categories

- `implementation/` — system information, software versions, infrastructure configuration and deployment outputs.
- `logs/` — command outputs, service logs and experimental records.
- `screenshots/` — visual evidence from Windows, Ubuntu, VMware and AWS.
- `videos/` — implementation and demonstration recordings.

## Evidence Naming Convention

Evidence files use a category prefix and sequential identifier.

Examples:

- `ENV-001-project-structure.png`
- `ENV-002-windows-systeminfo.txt`
- `ENV-007-tool-check.txt`
- `AWS-001-caller-identity-redacted.txt`
- `TF-001-terraform-version.txt`
- `CONN-001-private-ping.txt`
- `PERF-LAT-001.txt`
- `REL-001-recovery-test.txt`
- `SEC-001-ipsec-capture.pcap`

## Security Requirements

The following must not be committed:

- AWS credentials
- Pre-shared keys
- Private keys
- Terraform state files
- Unredacted AWS account information
- Sensitive public IP information
- `.tfvars` files containing secrets