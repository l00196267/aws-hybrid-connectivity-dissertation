# Automation

This directory contains the automation used to configure, test and analyse the hybrid connectivity laboratory.

## Components

- `ansible/` — Customer Gateway validation and support.
- `powershell/` — Windows-side operational automation.
- `python/` — parsers, statistical analysis and automated tests.

## Automated Test Suite

The current Python suite contains 36 tests covering parser behaviour, statistical calculations, UDP dataset completeness, publication-evidence SHA256 integrity, evidence-to-CSV reproduction and CSV-to-statistical-summary reproduction.

## Analysis Pipeline

The analysis pipeline regenerates tables and figures under:

- `../07-testing/results/tables/`
- `../07-testing/results/charts/`

## Continuous Integration

The GitHub Actions quality gate validates Python tests, full analysis-output rebuild, generated-output presence, Terraform formatting and validation, Ansible syntax and forbidden tracked files.

This automation supports RQ5 by making the evidence-to-result chain repeatable and testable.
