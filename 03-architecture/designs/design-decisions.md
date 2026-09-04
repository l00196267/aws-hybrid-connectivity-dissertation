# Architecture Design Decisions

## ADR-001 - AWS Site-to-Site VPN

AWS Site-to-Site VPN was selected as the hybrid connectivity mechanism
for the prototype.

The design allows evaluation across:

- performance;
- reliability;
- security;
- operational complexity;
- cost.

## ADR-002 - Simulated on-premises environment

A VMware-hosted Ubuntu system running strongSwan represents the
on-premises Customer Gateway.

This provides a controllable experimental environment without requiring
physical enterprise networking equipment.

## ADR-003 - Dual AWS VPN tunnels

Both AWS-provided IPsec tunnels are incorporated into the experimental
design.

This enables evaluation of:

- tunnel availability;
- controlled disruption;
- recovery;
- resilience.

## ADR-004 - Terraform

Terraform is used to define AWS infrastructure as code.

This supports:

- repeatability;
- version control;
- configuration review;
- reproducibility;
- drift investigation.

## ADR-005 - Monitoring

AWS CloudWatch and VPC Flow Logs provide operational visibility into
the hybrid connection.

## ADR-006 - Evidence-driven evaluation

Raw evidence is retained separately from processed results.

The analysis pipeline is:

Raw evidence
? Python parsing
? structured datasets
? statistical analysis
? dissertation tables and figures.

## ADR-007 - Automated validation

Python unit tests validate both evidence parsing and statistical
analysis.

The validated Sprint 15 pipeline currently contains 21 automated tests.
