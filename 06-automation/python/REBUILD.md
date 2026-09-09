# Safe evidence-to-results rebuild

This command rebuilds the reviewed historical dataset in a new local Git
checkout. It never writes generated results back to the source repository.

## Prerequisites

Python 3.10, Git, and the dependencies in `requirements.txt` are required.
Use a trusted checkout of this dissertation repository. The command executes
the repository's Python parser and analysis code; it is not an operating-system
sandbox for untrusted code.

From the repository root, run:

```powershell
python -B -m pip install -r 06-automation/python/requirements.txt
$Head = (git rev-parse HEAD).Trim()
python -B 06-automation/python/src/rebuild_results.py --repo . --expected-head $Head
```

The full commit SHA is required deliberately. The runner refuses a changed
baseline or locally modified source inputs, processed datasets, or statistical
tables. Unrelated unpublished work is not staged, restored, or deleted.

## What the command checks

The runner creates a uniquely named directory under the system temporary
directory, then makes a shallow clone of the local committed revision. Git
network transports are disabled. The clone uses LF checkout settings and
the repository's `.gitattributes` rule protects the published UDP JSON bytes.

It validates the published baseline, independently checks its statistical
tables, and validates the copy. It then removes generated CSVs in the copy,
runs the parser, validates the regenerated datasets, and compares all 80
records and 549 fields. Numeric values are compared exactly using the
dataset contract's typed values.

Next, it removes generated tables and chart files in the copy, runs the
analysis, checks the six statistical tables against independent calculations
at the recorded precision, and compares the published and rebuilt values
exactly. The historical baseline contains 35 summary rows and 340 fields.
Eight required PNG outputs are checked for a PNG signature and nonempty
content. This is not a visual review of dissertation figures.

## Report and failure handling

The command prints the path to `rebuild-report.json`. The report records
the source revision, completed stages, dataset and table counts, relative
source provenance, and generated-output hashes. It does not include raw
measurements, credentials, VPN endpoints, or private source-file contents.

The temporary checkout is retained on success and failure. Only generated
files inside that new checkout are removed before rebuilding. The command
does not perform Git staging, commits, pushes, AWS calls, Terraform
deployment, or repository cleanup. It does not install packages automatically.

On failure, inspect the retained report and the local parser/analysis logs.
Those logs may contain local paths or other diagnostic details, so review
them before sharing. Do not copy partial results into the source repository
or rerun the parser directly against the source checkout.

The historical sample counts and 340-field statistical contract are
intentional. New experiments require a reviewed update to the dataset
contract, source mappings, analytical interpretation, and regression tests.
A successful rebuild establishes consistency and reproducibility for the
retained data, not statistical significance or production availability.

## Regression tests

```powershell
python -B -m pytest 06-automation/python/tests/test_rebuild_results.py -v -p no:cacheprovider
```

The synthetic tests cover isolation, preservation, invalid revisions,
unsafe output locations, failed parser/analysis stages, and altered results.
The final integration test rebuilds the retained repository in a temporary
checkout and runs in the normal Python quality gate. It does not deploy AWS.

The earlier manual review is recorded in
`../../07-testing/REBUILD-VERIFICATION.md`; statistical interpretation is
recorded in `../../07-testing/STATISTICAL-REVIEW.md`. The original published
datasets and dissertation figures remain the source of record.
