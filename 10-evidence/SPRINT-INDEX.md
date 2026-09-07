# Sprint 1-17 Evidence Index

This index records the development chronology of the dissertation laboratory.

The repository evolved during the project, so not every sprint has an identically named directory. I have kept original evidence locations rather than moving historical files only to create a uniform folder structure.

| Sprint | Main focus | Primary evidence location | Current evidence status |
|---|---|---|---|
| 1 | Windows workstation and repository readiness | `../07-testing/sprint-1-readiness.md`, `implementation/ENV-*` | No direct Sprint 1-labelled directory in `10-evidence`; readiness evidence retained in original locations |
| 2 | Laboratory baseline and software/environment validation | `implementation/S2-*` | Direct retained evidence |
| 3 | AWS tooling and early implementation validation | `implementation/sprint-03/`, `implementation/S3-*` | Direct retained evidence |
| 4 | Terraform VPC foundation | `terraform/sprint-04/` | Direct retained evidence |
| 5 | Terraform private EC2 deployment and validation | `terraform/sprint-05/` | Direct retained evidence |
| 6 | VPN infrastructure and private connectivity | `terraform/sprint-06/`, `connectivity/sprint-06/` | Direct retained evidence |
| 7 | Controlled connectivity disruption and recovery | `connectivity/sprint-07/` | Direct retained evidence |
| 8 | Monitoring, logging and observability | `monitoring/sprint-08/` | Direct retained evidence |
| 9 | Security controls and network behaviour | `security/sprint-09/` | Direct retained evidence |
| 10 | Repeated latency and TCP throughput evaluation | `performance/sprint-10/` | Direct retained evidence |
| 11 | Reproducibility, resilience and AWS cost evaluation | `operations/sprint-11/` | Direct retained evidence |
| 12 | Final experimental evaluation and traceability | `evaluation/sprint-12/` | Direct retained evidence |
| 13 | Statistical results and dissertation-analysis transition | `writing/sprint-13/` | Direct retained evidence |
| 14 | Cross-dimensional analysis and evaluation mapping | `writing/sprint-14/` | Direct retained evidence |
| 15 | Automation and generated-results inventories | `automation/sprint-15/` | Direct retained evidence |
| 16 | No dedicated Sprint 16-labelled evidence retained | No direct Sprint 16 path | Gap left explicit; later evidence is not renamed retrospectively |
| 17 | VPN recovery diagnostics, UDP evaluation and evidence automation | `performance/sprint-17/`, `reliability/sprint-17/`, `automation/sprint-17/` | Direct retained evidence |

## Sprint 1 Note

Sprint 1 predates the later sprint-oriented evidence structure. The readiness checklist and `ENV-*` records document that phase, so they are not duplicated into a new historical folder.

## Sprint 16 Note

The tracked repository contains no direct `Sprint 16`, `sprint-16` or `S16-` evidence match. This index records that fact rather than assigning later material to Sprint 16 without supporting evidence.

## Sprint 17 Experimental Evidence

```text
2 VPN tunnels
x 3 offered rates
x 5 repeated runs
= 30 observations
```

Publication-ready UDP evidence is retained under `performance/sprint-17/udp-jitter/` and includes sanitised iperf3 JSON plus a SHA256 manifest.

The automated publication-integrity tests confirm the complete matrix and reproduce the processed dataset and statistical summary.
