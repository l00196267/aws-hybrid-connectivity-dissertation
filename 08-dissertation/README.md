## Current Implementation Status

### Sprint 1 — Environment Preparation

The Windows management workstation was prepared for the AWS hybrid connectivity experiments.

Completed activities:

- Confirmed Git installation.
- Confirmed Visual Studio Code installation.
- Installed AWS CLI v2.
- Installed Terraform.
- Installed Wireshark.
- Created the initial experimental log.
- Created the Sprint 1 readiness checklist.
- Created the Windows implementation evidence directory.
- Updated `.gitignore` to protect Terraform state, credentials, keys, logs and sensitive configuration files.

### Management Workstation

The Windows laptop is being used as the project management and infrastructure automation workstation.

Installed tooling includes:

- Visual Studio Code
- Git
- AWS CLI
- Terraform
- Wireshark
- PowerShell

### Simulated On-Premises Environment

A VMware Ubuntu virtual machine will represent the simulated on-premises customer gateway.

The Ubuntu environment will contain:

- strongSwan
- iperf3
- tcpdump
- traceroute
- OpenSSH
- Python
- supporting Linux networking tools

### Next Milestone

The next implementation milestone is:

> Establish a stable AWS Site-to-Site VPN tunnel between the Ubuntu VMware customer gateway and an AWS VPC, followed by a successful private ping to an EC2 instance.