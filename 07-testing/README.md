# Testing

This directory contains the experimental planning, procedures and results for the AWS Site-to-Site VPN evaluation.

## Current Files

- `experimental-log.md` — chronological record of implementation and testing activities.
- `sprint-1-readiness.md` — environment preparation and readiness checklist.

## Planned Test Categories

- Connectivity
- Latency
- Packet loss
- TCP throughput
- Reliability and recovery
- Security validation
- Cost
- Infrastructure reproducibility

Formal performance testing will begin only after stable private connectivity has been established through the VPN.

## Current Status

Sprint 1 Windows preparation has been completed.

The next steps are:

1. Validate the Windows tools after restart.
2. Prepare the Ubuntu VMware virtual machine.
3. Validate the Ubuntu network environment.
4. Confirm the customer gateway public IPv4 requirements.
5. Begin the AWS infrastructure deployment.