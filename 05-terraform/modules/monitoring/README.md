# Monitoring Module

This directory is reserved for reusable Terraform monitoring
configuration associated with the hybrid connectivity prototype.

Monitoring implemented during the experimental work includes:

- AWS VPN TunnelState metrics;
- CloudWatch VPN logging;
- CloudWatch log groups;
- tunnel-down observations;
- tunnel-recovery observations;
- VPC Flow Logs;
- billing monitoring.

Experimental monitoring evidence is retained under:

`10-evidence/monitoring/sprint-08/`

Before additional Terraform resources are added here, existing manually
or previously provisioned resources should be reviewed to prevent
duplicate CloudWatch resources.
