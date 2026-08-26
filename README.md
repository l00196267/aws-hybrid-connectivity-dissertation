# Evaluating AWS Site-to-Site VPN for Hybrid Cloud Connectivity

Postgraduate dissertation project evaluating an AWS Site-to-Site VPN
architecture using a simulated on-premises strongSwan Customer Gateway,
Terraform, AWS monitoring services, controlled failure testing and
quantitative performance measurements.

## Research Focus

This project evaluates hybrid connectivity across:

- Connectivity and routing
- Security
- Reliability and failover
- Performance
- Monitoring and observability
- Infrastructure reproducibility
- Cost governance

## Architecture

[architecture figure]

Simulated on-premises network
    ↓
Ubuntu strongSwan Customer Gateway
    ↓
AWS Site-to-Site VPN
    ↓
Dual IPsec tunnels
    ↓
Virtual Private Gateway
    ↓
Private AWS VPC workload

## Key Experimental Findings

- Dual-tunnel Site-to-Site VPN connectivity successfully established.
- Stable repeated latency testing delivered 500/500 probes on each tunnel
  with 0% packet loss.
- Repeated 64 MiB TCP throughput:
  - Tunnel 1 mean: 107.91 Mbps
  - Tunnel 2 mean: 107.95 Mbps
- Observed MTU boundary:
  - 1391-byte ICMP payload succeeded
  - 1392-byte payload failed
- Customer Gateway restart:
  - ~0.6 s observable data-plane interruption
  - ~7 s complete dual-tunnel recovery
- No manual tunnel intervention required after restart.
- VTI source-address behaviour affected AWS security-group enforcement.
- Terraform reproducibility was limited by mutable AMI resolution.
- VPN usage represented the dominant component of recorded VPC cost.

## Technology Stack

- AWS Site-to-Site VPN
- Amazon VPC
- Virtual Private Gateway
- EC2
- CloudWatch
- VPC Flow Logs
- Terraform
- Ubuntu
- strongSwan
- PowerShell
- Git/GitHub

## Repository Structure

...

## Evidence

Link each evaluation category to 10-evidence/.

## Limitations

- Simulated on-premises environment
- Internet-based transport
- Static routing
- Single AWS Region
- Finite experiment duration
- Findings are specific to the tested laboratory configuration

## Future Work

- BGP-based dynamic routing
- Certificate-based VPN authentication
- Secrets Manager integration
- Direct Connect comparison
- Transit Gateway / Cloud WAN architectures
- Extended performance sampling

## Security

No VPN PSKs, private SSH keys, AWS credentials or Terraform state
are intentionally committed to this repository.

## References

Official AWS documentation and relevant academic sources.
