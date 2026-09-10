# Experimental Testing

I use this directory to maintain the test design, scripts, processed datasets and generated results for my AWS Site-to-Site VPN evaluation.

Historical readiness material remains where it is useful for showing how the experimental environment developed.

## Test Areas

- `01-connectivity/` - reachability and routing validation;
- `02-performance/` - latency, packet loss and throughput evaluation;
- `03-reliability/` - tunnel disruption, failover and recovery evaluation;
- `04-security/` - security-control validation;
- `05-cost/` - AWS cost evaluation;
- `06-reproducibility/` - repeatability and infrastructure-consistency evaluation.

## Scripts

I retain operational test automation under `scripts/`, including controlled recovery and repeat-test tooling where applicable.

## Results

I separate analytical outputs into:

- `results/processed/` - structured datasets derived from retained evidence;
- `results/tables/` - statistical and analytical summaries;
- `results/charts/` - generated result visualisations;
- `results/raw/` - not used as a duplicate store for private raw evidence.

The retained source evidence remains under `10-evidence/`.

See `RESULTS-INDEX.md` for result and evidence navigation.

## Current Validation State

I validate the analytical results through automated tests, dataset-contract checks, publication-integrity checks, independent statistical audit and isolated evidence-to-results rebuild verification.

The current validation scope includes Sprint 10 performance data and Sprint 17 UDP publication evidence.

I do not hardcode a historical test count here. The current `pytest` collection and GitHub Actions run are the authoritative validation records for a particular repository revision.

## Evidence Separation

I use `07-testing/` for methodology, scripts, processed datasets and generated analytical outputs.

I use `10-evidence/` for retained experimental, operational and publication-safe source evidence.

This separation helps me distinguish source evidence from derived results.
