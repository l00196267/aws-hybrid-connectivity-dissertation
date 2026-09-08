# Statistical Review — AWS Hybrid Connectivity

**Reviewed revision:** `f6ca2bc1362e7af29f9b3015ea6feb00e33eb4f3`

This review recalculates the six published summary tables from the retained
processed measurements. It uses the existing observation units and does not
add experiments, estimate missing data or replace the original analysis.
The calculations were checked against a source-derived snapshot and then
against the retained Windows checkout. The audit is now being incorporated
into the repository's automated tests.

## What the existing analysis already does

The existing analysis calculates means, medians, sample standard deviations,
ranges and coefficients of variation. It also aggregates packet loss using
packet counts and separates TCP transfer sizes. These calculations should be
retained rather than rewritten simply to create a larger codebase.

The independent review found agreement across all six published summary
tables, covering 340 numerical and metadata fields at the tables' recorded
precision. This confirms the calculations reviewed here, not the scientific
validity of every measurement or an independent reproduction of every raw
parser.

## Latency

The five run-average RTTs give 14.6676 ms for Tunnel1 and 7.8000 ms for
Tunnel2. The observed difference, Tunnel2 minus Tunnel1, is -6.8676 ms.
The medians are 6.078 ms and 5.910 ms respectively. The difference between
means and medians matters: Tunnel1 includes a run averaging 33.496 ms, and
its highest recorded individual RTT is 339.970 ms.

Removing one run at a time changes the Tunnel1 mean to between 9.9605 and
16.9763 ms. This is a descriptive sensitivity check, not a reason to exclude
the high-latency run. All 1,000 recorded ICMP probes were received, but that
does not establish a zero-loss probability for future traffic. The available
CSV contains run summaries, so it cannot support individual-packet
percentiles such as p95 or p99.

The two tunnel series were collected sequentially. Matching run numbers
alone does not establish simultaneous paired observations, and the review
does not perform a paired significance test.

## TCP throughput

The 64 MiB transfers have five runs per tunnel. Their means are 107.908
Mbps and 107.954 Mbps, a difference of only 0.046 Mbps in the retained
sample. The 256 MiB transfers have three runs per tunnel, with means of
85.327 Mbps and 99.483 Mbps. The observed difference is 14.1567 Mbps.

For the 256 MiB group, Tunnel1 has a sample standard deviation of 25.882
Mbps, compared with 10.847 Mbps for Tunnel2. The larger-transfer result
therefore needs to be discussed alongside its variability and small sample.
The two transfer sizes should not be pooled into one overall TCP mean.

## UDP throughput, jitter and packet loss

The complete UDP matrix contains five runs per tunnel at each offered rate.
At 10 Mbps, both tunnels achieved approximately 99.9% of the offered rate.
At 50 Mbps, the mean achieved throughput was 48.9632 Mbps for Tunnel1
and 30.4764 Mbps for Tunnel2. At 100 Mbps, the corresponding means were
57.4658 and 42.6863 Mbps.

The Tunnel2 50 Mbps group is particularly variable: its sample standard
deviation is 14.5098 Mbps and its coefficient of variation is approximately
47.61%. Removing one run at a time changes its mean to between 25.6997
and 35.4816 Mbps. The low and high runs should therefore remain visible
rather than being hidden behind the group mean.

The reported UDP jitter is receiver-side iperf3 jitter. It is not the
standard deviation of the ICMP RTTs. Packet loss is calculated as the sum
of lost packets divided by the sum of received-side packet counts. A small
number of losses should not be interpreted as proof of a statistically
significant difference between tunnels. The experiment demonstrates
observed behaviour under these conditions, not a universal VPN throughput
ceiling or the cause of the performance difference.

## Recovery

The retained controlled restart records 150 transmitted probes, 147
received, three lost, a 200 ms probe interval, approximately 0.6 seconds
of observed data-plane interruption and approximately seven seconds to
complete dual-tunnel recovery.

These are two different recovery measures from one experiment. The
environmental repair and routing correction documented later in Sprint17
must not be treated as additional controlled failover repetitions. No
recovery-time confidence interval or general availability claim is
supported by this single event.

## Cost

The service-level total is approximately $18.58 including tax and $15.11
excluding tax. The VPC breakdown totals approximately $11.81, of which
$9.85 is VPN usage-hours and approximately $1.96 is public IPv4 usage.
VPN usage-hours account for 83.38% of the VPC cost in this reporting period.

The VPC breakdown is part of the service total, not an additional expense.
The source period is August 1–26, 2026, with the end date treated as
exclusive by the source parser. These charges do not establish VPN uptime
or a representative monthly operating cost. A cost comparison with
Direct Connect would need separately stated assumptions rather than
invented measurements.

## Remaining analytical work

The next code change should keep the existing analysis and add only
justified improvements: an independent numerical regression test, explicit
sample-size and uncertainty descriptions, and a safe rebuild that cannot
overwrite local figures unexpectedly. Raw-to-processed reconciliation for
the non-UDP datasets and the final research-question interpretation remain
separate checks.

The results support a discussion of performance, resilience and cost
trade-offs within the tested laboratory. They do not by themselves establish
causality, population-level significance or production availability.

## Evidence locations

- `07-testing/results/processed/` — six retained datasets.
- `07-testing/results/tables/` — six published summary tables.
- `06-automation/python/src/analyse_results.py` — existing calculations.
- `06-automation/python/src/validate_dataset.py` — dataset and provenance checks.
- `10-evidence/performance/sprint-10/` — latency and TCP source records.
- `10-evidence/performance/sprint-17/udp-jitter/` — published UDP JSON and manifest.
- `10-evidence/operations/sprint-11/` — controlled recovery and cost evidence.

**Status:** The independent numerical audit passed on the reviewed Windows
checkout. The repository regression and final research interpretation remain
pending. This is not a replacement dissertation chapter.
