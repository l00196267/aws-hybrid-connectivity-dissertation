# Reproducibility Evaluation

I evaluate reproducibility through several independent controls rather than through Infrastructure as Code alone.

## Controls I Use

- Terraform Infrastructure as Code;
- retained Git history;
- GitHub Actions quality gates;
- repeatable experimental procedures;
- retained publication-safe evidence;
- deterministic Python parsing;
- dataset-contract validation;
- publication-integrity validation;
- independent statistical recalculation;
- isolated evidence-to-results rebuild verification;
- environment and dependency documentation.

## Automated Validation

I keep the Python implementation and tests under `06-automation/python/`.

The validation suite has expanded during the dissertation. I use the current `pytest` collection and the GitHub Actions result for the relevant commit as the authoritative test record instead of keeping a fixed historical test count in this README.

## Rebuild Verification

My isolated rebuild workflow verifies that retained evidence can be processed in an isolated checkout and compared with the published structured datasets and statistical tables without replacing files in my working repository.

Supporting documentation includes:

- `../DATASET-CONTRACT.md`;
- `../STATISTICAL-REVIEW.md`;
- `../REBUILD-VERIFICATION.md`;
- `../../06-automation/python/REBUILD.md`.

## Evidence

I retain automation evidence under `10-evidence/automation/` and retain supporting implementation, testing and source evidence in the relevant evidence areas.

## Dependency Hardening

Before technical freeze, I will explicitly review the Python dependency declaration so that dependencies required by the tested rebuild environment are reproducible and documented.
