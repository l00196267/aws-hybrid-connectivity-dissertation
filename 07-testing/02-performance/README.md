# Performance Testing

I evaluate the performance of the hybrid VPN path using repeated measurements across both AWS Site-to-Site VPN tunnels.

## Metrics

My performance evaluation includes:

- ICMP latency;
- packet-loss observations;
- TCP throughput;
- UDP throughput;
- UDP jitter;
- UDP packet loss;
- transfer-size comparison;
- repeated measurements;
- comparison between Tunnel 1 and Tunnel 2.

## Primary Evidence

I retain my Sprint 10 repeated latency and TCP throughput evidence under `10-evidence/performance/sprint-10/`.

I retain my Sprint 17 UDP throughput, jitter and packet-loss experiment under `10-evidence/performance/sprint-17/`.

## Derived Results

Processed datasets are under `07-testing/results/processed/`, statistical tables are under `07-testing/results/tables/`, and generated figures are under `07-testing/results/charts/`.

## Measurement Interpretation

I treat iperf3 as application/data-plane test measurement.

I treat CloudWatch VPN metrics as AWS-side tunnel telemetry rather than as a replacement for the iperf3 measurements.

I treat observed differences between tunnels descriptively.

Because my experimental runs are limited and were not designed as a large randomized inferential study, I do not treat a lower mean or higher throughput in one set of runs as proof that one tunnel is inherently superior.

I retain variability, sample size and experimental limitations alongside the reported performance results.
