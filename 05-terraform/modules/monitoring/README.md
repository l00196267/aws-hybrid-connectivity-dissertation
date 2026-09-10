# Monitoring Module

I reserve this directory as a documentation placeholder for reusable Terraform monitoring configuration associated with my hybrid connectivity laboratory.

## Current Status

I do not currently treat this directory as an implemented Terraform monitoring module.

Monitoring that I configured, collected or validated during the experimental work includes:

- AWS Site-to-Site VPN telemetry;
- CloudWatch VPN logging;
- CloudWatch log groups;
- tunnel-down observations;
- tunnel-recovery observations;
- DPD observations;
- IKE and IPsec log evidence;
- VPC Flow Logs;
- billing and cost monitoring.

I retain the main VPN monitoring evidence under `10-evidence/monitoring/sprint-08/` and retain related security and cost evidence in their corresponding evidence locations.

## Before I Add Monitoring IaC

Before I add Terraform resources here, I will perform a read-only inventory of the existing AWS monitoring configuration.

I will use that inventory to avoid duplicate resources and to avoid changing historical experimental conditions without a clear research purpose.

The remaining monitoring decision points include whether a VPN `TunnelState` alarm and SNS notification path would materially strengthen the operational evaluation and whether CloudWatch Network Monitor would provide useful independent measurement during any final reliability experiment.

I will only implement either item if it directly strengthens the research evaluation and I understand its cost and operational effect.
