# Repository Security

This repository supports an academic AWS hybrid-connectivity dissertation.

Sensitive material is intentionally excluded from version control.

Excluded material includes:

- AWS credentials
- VPN pre-shared keys
- SSH private keys
- Terraform state
- Terraform binary plan files
- Terraform variable files
- Local secrets
- Packet captures
- Private machine and network evidence

Terraform state and saved plans may contain infrastructure identifiers or sensitive values and are therefore not committed.

VPN secrets and SSH private keys are retained only in the local environment.

Any accidental credential exposure should be treated as a security incident and the affected credential should be revoked or rotated immediately.
