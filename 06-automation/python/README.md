# Python Experimental Analysis Pipeline

This directory contains the evidence parser, statistical analysis code and
automated tests for the AWS hybrid-connectivity dissertation.

## Purpose and data flow

Retained experimental evidence -> `parse_results.py` -> processed CSV
datasets -> `analyse_results.py` -> statistical tables and figures.

The source evidence, processed datasets and aggregate results are separate.
The current data dictionary and validation plan are in
`../../07-testing/DATASET-CONTRACT.md`.

## Repository structure

```text
python/
├── src/
│   ├── __init__.py
│   ├── parse_results.py
│   └── analyse_results.py
├── tests/
│   ├── __init__.py
│   ├── test_parse_results.py
│   ├── test_analyse_results.py
│   └── test_publication_integrity.py
├── requirements.txt
└── README.md
```

## Prerequisites

Use Python 3.10 or a compatible environment and install the dependencies
from `requirements.txt`. Run commands from the repository root. A virtual
environment is recommended.

```powershell
python -m pip install -r 06-automation/python/requirements.txt
python -m pytest 06-automation/python/tests -v
```

The verified Commit 4 baseline contains 36 automated tests. The number is
a code-quality result, not an experimental sample size.

## Parsing and analysis

The parser reads the retained source evidence and writes the existing
processed datasets under `07-testing/results/processed/`. It is not a
dry-run command. Run it only when you intend to rebuild those outputs.

```powershell
python 06-automation/python/src/parse_results.py
python 06-automation/python/src/analyse_results.py
```

The analysis script reads the processed CSVs and produces outputs under
`07-testing/results/tables/` and `07-testing/results/charts/`.
Before replacing the committed baseline, use a clean working copy or
separate output directory and review the resulting diff.

The retained UDP publication dataset contains 30 runs. Its parser uses the
receiver-side iperf3 summary, and its integrity tests verify the expected
matrix and published evidence. Recovery, latency, TCP and cost datasets
have different observation units and must not be pooled indiscriminately.

## GitHub Actions

`.github/workflows/dissertation-quality-gate.yml` runs the Python tests,
rebuilds the analysis outputs and verifies six required CSV tables and eight
required PNG charts. Separate jobs validate Terraform, Ansible syntax and
forbidden tracked-file patterns. These checks do not deploy AWS resources
or establish that every scientific interpretation is correct.

## Evidence and limitations

Use `../../07-testing/RESULTS-INDEX.md` and
`../../10-evidence/SPRINT-INDEX.md` for evidence navigation. Raw private
material remains outside the publication set. Current-tree safety checks do
not remove historical Git objects.

The canonical dataset contract, additional provenance checks and statistical
review remain open work. Do not report them as completed until their tests
and clean rebuild have passed.
