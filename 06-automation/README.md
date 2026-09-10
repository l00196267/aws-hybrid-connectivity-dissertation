# Automation

I use this directory for automation that supports configuration validation, testing, analysis and reproducibility in my hybrid connectivity laboratory.

## Components

- `ansible/` - customer-gateway validation and support;
- `powershell/` - Windows-side operational and repository-safety automation;
- `python/` - evidence parsing, dataset validation, statistical analysis, independent audit, rebuild verification and automated tests.

## Python Validation

I use automated Python tests to validate the analytical pipeline and publication evidence.

The suite has expanded during the dissertation, so I do not hardcode an old test count in this README. I treat the current `pytest` collection and the GitHub Actions result for the relevant commit as the authoritative test record.

My current validation coverage includes parser behaviour, analytical calculations, dataset-contract checks, UDP evidence completeness, publication-integrity checks, evidence-checkout portability, independent statistical recalculation, evidence-to-dataset reproduction, dataset-to-statistical-summary reproduction and isolated evidence-to-results rebuild verification.

## Analysis Pipeline

My Python pipeline produces and validates structured outputs under:

- `../07-testing/results/processed/`;
- `../07-testing/results/tables/`;
- `../07-testing/results/charts/`.

I keep parsing, validation, analysis and independent audit as separate concerns so that a result is not trusted only because the same code produced and checked it.

## Continuous Integration

I use GitHub Actions as a quality gate for the repository.

The workflow validates relevant Python, Terraform, Ansible, publication and repository-safety checks without treating CI as an AWS deployment mechanism.

## Research Contribution

This automation supports my reproducibility research question by making the evidence-to-result chain reviewable, repeatable, independently checkable and testable.
