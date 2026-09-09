# Independent Rebuild Verification

**Status:** Passed for the reviewed dataset and statistical-output scope.
**Recorded:** 2026-09-09.
**Source revision:** `cce324fa256fdb1b9d6dbac405bb21dfbb95e3aa`.
**Commit:** `test(stats): add independent statistical audit`.

This checkpoint records the results of the local Windows verification shown in the retained console output. It is a review record, not a newly generated experimental measurement or a claim that every dissertation task is complete.

## Verification scope

The retained evidence was parsed in a separate temporary copy of the reviewed repository. The rebuilt datasets were validated and compared with the published datasets. The analysis was then executed in that copy, and its six statistical tables were checked against independent calculations and the published tables.

The original repository's processed datasets, statistical tables, Word draft, S13-007 note and locally modified SVG figures were not replaced.

| Dataset | Rows | Numeric fields | Total fields |
| --- | ---: | ---: | ---: |
| latency.csv | 10 | 80 | 90 |
| throughput.csv | 16 | 80 | 96 |
| jitter.csv | 30 | 210 | 240 |
| recovery.csv | 1 | 7 | 8 |
| cost.csv | 7 | 7 | 35 |
| vpc-cost.csv | 16 | 16 | 80 |
| **Total** | **80** | **400** | **549** |

All natural keys and values agreed exactly, without a numeric rounding tolerance. The comparison did not require identical CSV byte formatting or row order.

## Statistical reconstruction

The temporary analysis completed successfully. Its six tables were independently recalculated using the recorded precision policy, and the rebuilt table values also agreed exactly with the published values.

| Statistical table | Rows | Fields checked |
| --- | ---: | ---: |
| latency-statistical-summary.csv | 2 | 28 |
| throughput-statistical-summary.csv | 4 | 40 |
| udp-jitter-statistical-summary.csv | 6 | 132 |
| recovery-summary.csv | 1 | 8 |
| cost-service-summary.csv | 6 | 36 |
| vpc-cost-summary.csv | 16 | 96 |
| **Total** | **35** | **340** |

The independent statistical audit remains in `06-automation/python/src/audit_statistics.py`; its interpretation and limitations are recorded in `07-testing/STATISTICAL-REVIEW.md`.

## Temporary-copy diagnostic

The initial ZIP-based copy failed the UDP provenance check. All 30 published JSON files in the original checkout matched the sanitization manifest, while none of the corresponding archive copies matched. The exact cause of the byte difference was not established.

The 30 verified original JSON files were copied into the temporary checkout and verified again against their manifest hashes. Dataset validation then passed. The temporary analysis script was also replaced with the locally verified version after checking its committed identity using Git's path filters. No source measurement or manifest value was changed to make validation pass.

This diagnostic is relevant to future Windows rebuild instructions: a copied file must not be assumed byte-identical merely because it came from a Git archive. Published evidence should be checked against its recorded hashes.

## CI and local test evidence

The Commit 7 quality gate completed successfully:

- Run: https://github.com/l00196267/aws-hybrid-connectivity-dissertation/actions/runs/34289755314
- Source SHA: `cce324fa256fdb1b9d6dbac405bb21dfbb95e3aa`
- Linux Python suite: 104 passed.
- Windows Python suite: 103 passed, 1 skipped because symlinks were unavailable.
- Dataset provenance, analysis rebuild, and the repository security, Ansible and Terraform validation jobs passed.

The CI rebuild is separate from the local evidence-to-table reconstruction described above.

## Interpretation and remaining work

This establishes numerical consistency and reproducibility for the reviewed retained dataset. It does not establish statistical significance, causal tunnel superiority, production availability, a recovery-time distribution, or a monthly cost forecast. The controlled recovery result remains one event, and the performance comparisons remain descriptive.

The comparison utilities used in this local review have not yet been integrated into the repository as a supported rebuild entrypoint. That integration, the remaining implementation/runbook review, sprint chronology, monitoring reconciliation, references and repository cleanup remain separate work. Final Word production, figure replacement, video and presentation are deferred.

No new AWS experiment, infrastructure deployment, commit or push was performed during this isolated rebuild.