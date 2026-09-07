# Dissertation Evidence Index

This index provides a technical entry point into retained evidence for the AWS Site-to-Site VPN dissertation.

For chronological navigation across Sprint 1 to Sprint 17, see `10-evidence/SPRINT-INDEX.md`.

## Implementation and Environment

`10-evidence/implementation/`

## Terraform and Infrastructure

`10-evidence/terraform/`

Supports implementation traceability and RQ5.

## Connectivity and Routing

`10-evidence/connectivity/`

Supports RQ1 and RQ2.

## Monitoring and Observability

`10-evidence/monitoring/sprint-08/`

Supports operational evaluation and RQ5.

## Security

`10-evidence/security/sprint-09/`

Supports RQ3 and contributes to RQ4.

## Performance

TCP: `10-evidence/performance/sprint-10/`

UDP: `10-evidence/performance/sprint-17/udp-jitter/`

Supports RQ1.

## Reliability and Recovery

Controlled recovery: `10-evidence/connectivity/sprint-07/`

Later diagnostics: `10-evidence/reliability/sprint-17/`

The two are kept distinct so operational troubleshooting is not silently presented as a controlled experiment.

## Reproducibility and Cost

`10-evidence/operations/sprint-11/`

Supports RQ4 and RQ5.

## Final Evaluation

`10-evidence/evaluation/sprint-12/`

## Results and Analysis Material

- `10-evidence/writing/sprint-13/`
- `10-evidence/writing/sprint-14/`

## Automation Evidence

`10-evidence/automation/`

## Evidence-to-Result Navigation

Testing and generated results are indexed in `07-testing/RESULTS-INDEX.md`.

```text
test design
    -> retained evidence
    -> processed dataset
    -> statistical analysis
    -> dissertation result
```
