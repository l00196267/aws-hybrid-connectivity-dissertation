# Laboratory Environment

This directory documents the laboratory used to simulate hybrid data-centre-to-cloud connectivity.

## Laboratory Model

The implementation uses a simulated on-premises Ubuntu environment and an AWS VPC environment.

The on-premises side is represented by an Ubuntu virtual machine running strongSwan. The AWS side contains the VPC, VPN resources and private test workload.

## Directory Structure

- `aws/` — AWS side of the laboratory.
- `vmware/` — VMware-based simulated on-premises environment.
- `vmware/ubuntu-customer-gateway/` — Ubuntu Customer Gateway host used for strongSwan, routing and network testing.

## Role in the Experiment

The laboratory supports IPsec tunnel establishment, private routing, dual-tunnel testing, latency and throughput measurement, jitter and packet-loss testing, controlled recovery experiments, monitoring validation and security-control validation.

## Limitation

This is a controlled laboratory and not a production data-centre deployment. The on-premises side is virtualised and the VPN uses Internet transport.
