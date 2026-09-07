# Testing Results Index

This index connects the experimental test design in `07-testing/` with retained evidence in `10-evidence/`.

| Test area | Main retained evidence | Main result material |
|---|---|---|
| Connectivity and routing | `../10-evidence/connectivity/` | connectivity records and processed latency data |
| Reliability and recovery | `../10-evidence/connectivity/sprint-07/`, `../10-evidence/reliability/sprint-17/` | `results/processed/recovery.csv`, `results/tables/recovery-summary.csv` |
| Monitoring | `../10-evidence/monitoring/sprint-08/` | CloudWatch and VPN monitoring evidence |
| Security | `../10-evidence/security/sprint-09/` | security-control and network-behaviour evidence |
| TCP performance | `../10-evidence/performance/sprint-10/` | throughput and latency summaries |
| UDP performance | `../10-evidence/performance/sprint-17/udp-jitter/` | `results/processed/jitter.csv`, `results/tables/udp-jitter-statistical-summary.csv` |
| Reproducibility | `../10-evidence/operations/sprint-11/`, `../10-evidence/automation/` | Terraform and evidence-integrity validation |
| Cost | `../10-evidence/operations/sprint-11/` | cost summaries |
| Final evaluation | `../10-evidence/evaluation/sprint-12/` | cross-question evaluation material |
| Results traceability | `../10-evidence/writing/sprint-13/`, `../10-evidence/writing/sprint-14/` | statistical and cross-dimensional analysis material |

## UDP Experimental Matrix

```text
2 tunnels x 3 target rates x 5 repeated runs = 30 observations
```

The publication-ready JSON files are protected by a SHA256 manifest and checked automatically by the Python integrity tests.

## Generated Outputs

The main generated result locations are `results/processed/`, `results/tables/` and `results/charts/`.

The GitHub Actions quality gate rebuilds the analytical outputs from a clean checkout and verifies the required result files are recreated.
