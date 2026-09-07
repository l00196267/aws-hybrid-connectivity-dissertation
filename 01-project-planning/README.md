# Project Planning

This directory contains the planning material that defines the scope of my AWS hybrid connectivity dissertation.

## Research Direction

The project evaluates AWS Site-to-Site VPN connectivity between a simulated on-premises environment and AWS.

The current research questions are maintained in `supervisor-meetings/Research_Questions.md`.

The primary question evaluates the design and implementation across performance, reliability, security and cost. The secondary questions cover measured network behaviour, recovery, security controls, trade-offs and reproducibility.

## Contents

- `proposal/` — original dissertation proposal material.
- `supervisor-meetings/` — research-question and supervisor-alignment material.

## Project Scope

Included in the implemented laboratory:

- simulated on-premises Ubuntu Customer Gateway
- strongSwan
- AWS Site-to-Site VPN
- dual AWS-managed VPN tunnels
- private VPC workload
- Terraform
- monitoring and retained evidence
- connectivity, performance, reliability, security and cost evaluation

Direct Connect, multi-region deployment and production-scale hybrid networking are outside the implemented experimental scope.

## Traceability

Research-question-to-test traceability is documented through:

- `../07-testing/`
- `../EVIDENCE-INDEX.md`
- `../10-evidence/SPRINT-INDEX.md`

The planning documents define what the dissertation investigates; the testing and evidence directories record how those questions were evaluated.
