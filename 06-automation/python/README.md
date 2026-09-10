# Python Experimental Analysis Pipeline

This directory contains the evidence parser, statistical analysis, independent
validation and regression tests used for the AWS hybrid-connectivity dissertation.
The retained measurements are the source of record. Rebuilding them does not
create a new experiment.

## Data flow and source of record

Retained evidence -> `parse_results.py` -> six processed CSVs ->
`analyse_results.py` -> statistical tables and figures.

`validate_dataset.py` checks the processed data and source provenance without
changing measurements. `audit_statistics.py` independently recalculates the
published summaries. `rebuild_results.py` runs the complete chain in a new
local Git checkout and compares the result with the published baseline.

The data dictionary is in `../../07-testing/DATASET-CONTRACT.md`. The result
locations and evidence links are in `../../07-testing/RESULTS-INDEX.md` and
`../../10-evidence/SPRINT-INDEX.md`. Private raw captures remain outside the
publication set; the published UDP JSONs are retained with their manifest.

## Structure

```text
python/
├── src/
│   ├── __init__.py
│   ├── parse_results.py
│   ├── analyse_results.py
│   ├── validate_dataset.py
│   ├── audit_statistics.py
│   └── rebuild_results.py
├── tests/
│   ├── __init__.py
│   ├── test_parse_results.py
│   ├── test_analyse_results.py
│   ├── test_publication_integrity.py
│   ├── test_dataset_contract.py
│   ├── test_statistical_audit.py
│   ├── test_evidence_checkout.py
│   └── test_rebuild_results.py
├── requirements.txt
├── REBUILD.md
└── README.md
```

## Prerequisites and tests

Use Python 3.10, Git and the dependencies in `requirements.txt`. From the
repository root:

```powershell
python -B -m pip install -r 06-automation/python/requirements.txt
python -B -m pytest 06-automation/python/tests -v -p no:cacheprovider
```

The reviewed dependency file pins pandas 2.2.1, matplotlib 3.8.4 and pytest
9.1.1. A successful test run is not a new experimental sample. At commit
`4bd0f0f19a272011e5c7348bddbd1f06741565d4`, the Windows suite reported
117 passed and one skipped because symlinks were unavailable. GitHub Actions
run #14 reported 118 passed on Linux. The five checkout-regression tests and
the real-repository rebuild integration test are included in that suite.

## Validate the retained datasets

```powershell
python -B 06-automation/python/src/validate_dataset.py --repo .
```

The validator checks the six schemas, natural keys, numeric ranges, packet
accounting, historical sample matrices and source inventory. It verifies the
30 published UDP JSON files against their sanitized SHA256 manifest.

For a machine-readable, read-only provenance report:

```powershell
python -B 06-automation/python/src/validate_dataset.py --repo . --manifest
```

The report records relative source paths and hashes of exact file bytes. It
does not prove that the original measurements were scientifically correct.
The repository's `.gitattributes` rule disables text conversion for the
published UDP JSONs, preserving their recorded hashes across Git checkouts.
The `--no-baseline` option relaxes historical processed-data counts, not the
published UDP source inventory. New experiments require a reviewed change to
the contract and source mappings.

## Independent statistical audit

```powershell
python -B 06-automation/python/src/audit_statistics.py --repo .
```

Use `--json` for the full report. The audit validates the retained datasets
first, checks all six published summary tables at their recorded precision,
and includes descriptive leave-one-out sensitivity checks. It is read-only
and rejects locally modified analysis inputs. The reviewed baseline covers
35 summary rows and 340 fields. Its interpretation and limitations are in
`../../07-testing/STATISTICAL-REVIEW.md`.

## Safe evidence-to-results rebuild

**Use this command for reproduction instead of running the writing scripts
against the original checkout.** The detailed runbook is [REBUILD.md](REBUILD.md).

```powershell
$Head = (git rev-parse HEAD).Trim()
python -B 06-automation/python/src/rebuild_results.py --repo . --expected-head $Head
```

The runner requires a full commit SHA and an unchanged reviewed baseline.
It creates a temporary local Git checkout, validates the published data,
checks Python dependencies, runs the parser and analysis there, and compares
all 80 processed records and 549 fields. It independently checks the six
statistical tables and compares their 340 fields with the published values.
Eight required PNGs are checked for nonempty content and a PNG signature.
The source checkout's published results and protected work are not replaced.

The runner prints the location of `rebuild-report.json`. It retains the
isolated checkout and local stage logs on success or failure. Review logs
before sharing them, and never copy partial outputs over the originals.
The command executes trusted repository Python code; it is not a security
sandbox for untrusted code. It does not install dependencies automatically.

The earlier manual verification is recorded in
`../../07-testing/REBUILD-VERIFICATION.md`. The current automated gate was
verified on Windows and Linux at the commit above. These checks establish
consistency and reproducibility for the retained data, not statistical
significance, causal tunnel superiority or production availability.

## Direct parser and analysis commands

The original scripts write to the existing result directories and are **not
dry-run commands**. They remain available for controlled development, but
should not be used to reproduce the published baseline in the working tree.

```powershell
python -B 06-automation/python/src/parse_results.py
python -B 06-automation/python/src/analyse_results.py
```

Outputs are under `07-testing/results/processed/`, `results/tables/` and
`results/charts/`. The UDP parser uses receiver-side iperf3 summaries. ICMP
run summaries, TCP transfers, UDP runs, one recovery event and cost records
have different observation units and must not be pooled indiscriminately.

## GitHub Actions and remaining scope

The workflow in `.github/workflows/dissertation-quality-gate.yml` runs the
Python suite, validates source provenance and uploads a provenance artifact.
The Python suite now includes the isolated raw-evidence-to-table rebuild.
A separate workflow step rebuilds analysis outputs from the processed CSVs
and checks six required tables and eight PNGs. Separate jobs check Terraform
formatting/validation, Ansible syntax and forbidden tracked-file patterns.

The workflow does not deploy AWS resources. Passing security patterns does
not establish that all repository history is free of sensitive material.
Monitoring reconciliation, infrastructure runbooks, sprint chronology,
references and repository cleanup remain separate review work. Final Word,
figures, video and presentation production are deferred.
