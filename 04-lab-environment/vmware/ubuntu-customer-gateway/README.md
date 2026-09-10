# Ubuntu Customer Gateway

I use a VMware Ubuntu virtual machine to represent the simulated on-premises customer gateway in my hybrid connectivity laboratory.

## Implemented Components

I use the components required to establish, observe and test the hybrid VPN path, including:

- Ubuntu LTS;
- strongSwan;
- iperf3;
- tcpdump;
- traceroute and Linux networking utilities;
- Python where required by supporting test activity;
- SSH and local administrative tools.

I retain exact operating-system, software-version and environment evidence under `10-evidence/` instead of duplicating volatile version information in this README.

## Role in My Architecture

I use this virtual machine to:

- represent the on-premises side of the hybrid environment;
- terminate the IPsec tunnels with strongSwan;
- provide the local routing required by the VPN test environment;
- inspect tunnel state;
- inspect routing behaviour;
- generate and receive controlled test traffic;
- participate in tunnel disruption, failover and recovery experiments;
- correlate local strongSwan behaviour with AWS-side telemetry.

The AWS Customer Gateway resource represents this external VPN endpoint inside AWS. It is not the Ubuntu virtual machine itself.

## Laboratory Documentation

I document the laboratory through retained evidence covering:

- host and operating-system information;
- VMware configuration;
- network configuration;
- software versions;
- customer-gateway preparation;
- strongSwan configuration and validation;
- connectivity tests;
- routing behaviour;
- failover and recovery observations;
- performance tooling.

Supporting build documentation and sanitized examples are retained in this directory where appropriate.

## Reproducibility

My objective is to document enough of the environment for another technically competent reader to understand and reproduce the design without publishing sensitive environment-specific values.

I therefore separate reproducible configuration, experimental procedure, environment-specific evidence, and credentials or secrets.

## Security

I do not commit VPN pre-shared keys, private keys, AWS credentials, passwords, unredacted sensitive public endpoint information, or sensitive VPN configuration values.

Where I retain configuration examples, I use placeholders or redacted values so that the implementation can be understood without exposing credentials or secrets.
