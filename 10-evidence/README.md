# Evidence Repository

This directory contains retained evidence supporting implementation, testing and evaluation of the AWS Site-to-Site VPN dissertation laboratory.

Evidence is organised by technical purpose rather than forcing every sprint into a separate top-level directory.

## Current Evidence Categories

- `implementation/` — environment baselines and early implementation evidence.
- `terraform/` — Terraform planning, deployment and validation evidence.
- `connectivity/` — private reachability, routing and tunnel validation.
- `monitoring/` — CloudWatch, VPN logging and observability evidence.
- `security/` — security controls and network-behaviour validation.
- `performance/` — latency, TCP throughput and UDP performance evidence.
- `reliability/` — later recovery and operational diagnostics.
- `operations/` — resilience, reproducibility and cost evidence.
- `evaluation/` — final evaluation and research-question traceability.
- `automation/` — automation and generated-results inventory evidence.
- `writing/` — retained analysis and dissertation-transition material.
- `screenshots/` — selected visual evidence.

## Sprint Navigation

Sprint 1 through Sprint 17 chronology is documented in `SPRINT-INDEX.md`.

Not every sprint has a dedicated `sprint-XX` folder. Historical evidence is left in its original location rather than moved only to make the directory structure uniform.

## Publication Safety

The repository must not contain AWS credentials, VPN pre-shared keys, private SSH keys, Terraform state, sensitive `.tfvars`, unnecessary account-specific identifiers or publication-sensitive VPN endpoint information.

## Evidence Integrity

Sprint 17 UDP publication evidence includes a SHA256 manifest.

Automated integration tests validate the 30 expected JSON files, the complete experimental matrix, sanitised-file hashes, parser reproduction of the processed dataset and statistical reproduction of the committed summary.
