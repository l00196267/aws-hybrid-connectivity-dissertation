# Python Experimental Analysis Pipeline

This directory contains the evidence parser, statistical analysis code and
automated tests used for the AWS hybrid-connectivity dissertation.

## Data flow

I retained the experimental evidence separately from the processed CSVs and
the tables used in the dissertation. The pipeline is:

Retained evidence -> `parse_results.py` -> processed CSVs ->
`analyse_results.py` -> statistical tables and figures.

`validate_dataset.py` checks the processed data and records the source-file
hashes without changing the measurements. The data dictionary and historical
sample counts are documented in `../../07-testing/DATASET-CONTRACT.md`.

## Structure

```text
python/
├── src/
│   ├── __init__.py
│   ├── parse_results.py
│   ├── analyse_results.py
│   └── validate_dataset.py
├── tests/
│   ├── __init__.py
│   ├── test_parse_results.py
│   ├── test_analyse_results.py
│   ├── test_publication_integrity.py
│   └── test_dataset_contract.py
├── requirements.txt
└── README.md
```

## Prerequisites and tests

Use Python 3.10 or a compatible environment. From the repository root:

```powershell
python -m pip install -r 06-automation/python/requirements.txt
python -m pytest 06-automation/python/tests -v
```

At the Commit 6 baseline, 89 tests passed in GitHub Actions. The local
Windows run reported 88 passed and one skipped because symlink creation
was unavailable. A test count is not an experimental sample size. Run
the complete suite again after each code change.

## Validate the retained datasets

This command reads the six processed CSVs and their recorded sources. It
checks schemas, natural keys, numeric ranges, packet accounting and the
historical test matrices. It also checks that the published UDP JSON files
still match their SHA256 manifest.

```powershell
python 06-automation/python/src/validate_dataset.py --repo .
```

To produce a machine-readable provenance report without writing files:

```powershell
python 06-automation/python/src/validate_dataset.py --repo . --manifest
```

The report contains relative source paths and SHA256 hashes of the exact
bytes in the checkout. It does not include raw measurements, credentials
or connection endpoints. Text-file line-ending changes can change a raw
hash even when the numerical data are unchanged. The UDP publication
manifest remains the authority for its recorded sanitized-file hashes.

The baseline matrix is specific to this experiment. The 16 TCP records
comprise ten 64 MiB runs and six 256 MiB runs. The recovery dataset contains
one controlled experiment. The optional `--no-baseline` mode relaxes the
historical processed-data counts, but it does not change the recorded UDP
source inventory. Extending the experiment requires an explicit update to
the source mapping and data contract.

## Parsing and analysis

The parser and analysis scripts write to the existing results directories.
They are not dry-run commands. Run them only when you intend to rebuild
those outputs, preferably in a clean working copy.

```powershell
python 06-automation/python/src/parse_results.py
python 06-automation/python/src/analyse_results.py
```

The current outputs are under `07-testing/results/processed/`,
`07-testing/results/tables/` and `07-testing/results/charts/`. The UDP
parser uses the receiver-side iperf3 summary. Latency, TCP, UDP, recovery
and cost have different observation units and must not be pooled as though
they were repeated measurements of the same quantity.

## GitHub Actions and evidence

The quality gate runs the Python tests, validates the dataset contract and
produces a provenance artifact. It then rebuilds the analysis outputs and
checks six required CSV tables and eight required PNG charts. Separate jobs
check Terraform, Ansible syntax and forbidden tracked-file patterns.

These checks do not deploy AWS resources. They also do not establish that
every statistical interpretation is correct. Source hashes establish byte
identity, while the parser and analysis tests establish specific parts of
the evidence-to-result chain.

Use `../../07-testing/RESULTS-INDEX.md` and
`../../10-evidence/SPRINT-INDEX.md` to locate the retained evidence.
Private raw material remains outside the publication set. The broader
statistical review, monitoring documentation and remaining sprint
documentation are still open work.

## Independent statistical audit

The numerical audit recalculates all six published summary tables using
independent Python arithmetic. It checks each reported field at the
table's recorded precision and includes descriptive leave-one-out checks.

```powershell
python -B 06-automation/python/src/audit_statistics.py --repo .
```

Use `--json` to print the full report. The audit validates the retained
datasets first and refuses to analyse locally modified input files.
It does not rewrite datasets, tables or figures. Git output is decoded
explicitly as UTF-8, so a Windows repository path containing accented
characters does not require changing the system locale.

The test suite includes synthetic regression tests and a check against
the retained repository. The existing GitHub Actions Python job runs
these tests automatically. A successful audit confirms the calculations
covered by the checks; it does not establish causality, statistical
significance or production availability.

The interpretation and limitations are recorded in
`../../07-testing/STATISTICAL-REVIEW.md`. The existing analysis remains
unchanged. A safe temporary-directory rebuild and the remaining
documentation review are separate pending work.
