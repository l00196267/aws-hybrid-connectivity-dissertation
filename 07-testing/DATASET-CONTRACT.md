# Experimental Dataset Contract

**Status:** Contract for the reviewed baseline; not a new measurement.
**Revision:** `b272693214305f69499b40a6d6ae5542007e6e8e`.
**Research scope:** RQ1–RQ5, with separate performance, recovery and cost
datasets. This contract defines how existing evidence becomes analytical data.

## Canonical sources

The canonical processed datasets remain in `07-testing/results/processed/`.
The analysis outputs remain in `07-testing/results/tables/` and
`07-testing/results/charts/`. Do not create a second copy of the same dataset
merely to obtain a different directory structure.

| Dataset | Observed rows | Observation unit | Natural key |
|---|---:|---|---|
| `latency.csv` | 10 | One repeated ICMP run | `tunnel`, `run` |
| `throughput.csv` | 16 | One TCP transfer run | `tunnel`, `transfer_mib`, `run` |
| `jitter.csv` | 30 | One UDP receiver-side run | `tunnel`, `target_mbps`, `run` |
| `recovery.csv` | 1 | One controlled recovery experiment | `experiment` |
| `cost.csv` | 7 | One service/period cost record | `service`, `period_start`, `period_end` |
| `vpc-cost.csv` | 16 | One usage-type/period cost record | `usage_type`, `period_start`, `period_end` |

The row counts above are the observed baseline supplied by the repository
discovery. They are not universal sample-size requirements. For UDP, the
retained experimental design additionally specifies the complete matrix:
two tunnels × three offered rates (10, 50, 100 Mbps) × five runs = 30.
For TCP, the current dataset contains ten 64 MiB runs and six 256 MiB runs;
do not silently describe both transfer-size groups as having five runs each.

## Data dictionary

### Latency

`tunnel` (category), `run` (integer), `packets_transmitted` (integer),
`packets_received` (integer), `packet_loss_pct` (percent), `min_ms`,
`avg_ms`, `max_ms`, `mdev_ms` (milliseconds).

The row represents a summary of a ping run, not an individual packet.
The original run-level source files are:

- `10-evidence/performance/sprint-10/S10-002-tunnel1-repeated-latency.txt`
- `10-evidence/performance/sprint-10/S10-003-tunnel2-repeated-latency.txt`

### TCP throughput

`tunnel` (category), `run` (integer), `transfer_mib` (MiB),
`sent_mib` (MiB), `time_seconds` (seconds), `throughput_mbps` (Mbps).

The natural key includes transfer size because run numbers restart for
the 64 MiB and 256 MiB experiments. Original source files are
`S10-015`, `S10-016`, `S10-019` and `S10-020` under the Sprint 10
performance evidence directory.

### UDP throughput, jitter and packet loss

`tunnel` (category), `target_mbps` (Mbps), `run` (integer),
`measured_mbps` (Mbps), `jitter_ms` (milliseconds),
`lost_packets` (integer), `total_packets` (integer),
`packet_loss_percent` (percent).

The existing parser treats iperf3 `end.sum_received` as the measurement
source. Throughput is bits/s divided by 1,000,000. The raw-to-published
relationship is recorded in
`10-evidence/performance/sprint-17/udp-jitter/S17-UDP-SANITIZATION-MANIFEST.csv`.
Preserve the original 30 JSON files and their manifest; do not regenerate
or replace raw observations with synthetic data.

### Recovery

`experiment` (category), `packets_transmitted`, `packets_received`,
`packets_lost` (integers), `packet_loss_pct` (percent),
`probe_interval_ms` (milliseconds),
`observed_data_plane_interruption_s` (seconds),
`complete_dual_tunnel_recovery_s` (seconds).

The current row describes the controlled strongSwan restart and records
150 transmitted packets, 147 received, 3 lost, a 200 ms probe interval,
approximately 0.6 s observed interruption and approximately 7 s complete
dual-tunnel recovery. It is one experiment, not a sample of repeated
recovery durations. Environmental recovery in Sprint 17 must remain
separate.

### AWS costs

`cost.csv`: `service`, `cost_usd`, `unit`, `period_start`, `period_end`.

`vpc-cost.csv`: `usage_type`, `cost_usd`, `unit`, `period_start`, `period_end`.

These are Cost Explorer records. The existing parser reads
`UnblendedCost`, and the source evidence is retained under
`10-evidence/operations/sprint-11/`. Treat period boundaries as the
source-defined reporting interval. Do not combine the service and VPC
breakdowns as independent expenditures, and do not confuse tax-inclusive
billing totals with technical costs excluding tax.

## Validation rules for the next implementation

The dataset validator must reject unexpected schemas, duplicate natural
keys, invalid numeric values and missing required measurements. Check
nonnegative throughput, duration, jitter and packet counts; valid
percentage ranges; received/lost/transmitted relationships where the
source semantics permit them; and `min_ms <= avg_ms <= max_ms`.

For UDP, validate the exact 30-key matrix, integer packet counts,
`lost_packets <= total_packets`, and agreement between the reported
loss percentage and packet counts within a justified numerical tolerance.
Use the existing publication-integrity test as the raw-evidence authority.
Do not invent absent timestamps, sample metadata or software versions.

Record a stable source path and SHA256 for every input used to build an
analytical dataset. The source hash proves byte identity, not the
scientific correctness of the measurement. Unknown historical metadata
must remain explicitly unknown.

## Statistical analysis policy

Keep raw observations, processed run-level values and aggregate summaries
distinct. Report sample count, central tendency, variability and units.
Use descriptive statistics as the default. Any confidence interval,
hypothesis test or causal interpretation requires a justified method,
assumptions and an appropriate experimental design.

The next implementation should rebuild datasets and tables in a clean
temporary directory before replacing committed outputs. It must compare
expected schemas and numerical results with the retained baseline, and
must fail with a nonzero exit code on a validation error.

## Pending work

Implement the validator and provenance manifest, add regression tests,
reconcile the exact latency/TCP/recovery source records, and review all
statistical calculations against the research questions. The present
document does not claim those additional checks have already passed.
