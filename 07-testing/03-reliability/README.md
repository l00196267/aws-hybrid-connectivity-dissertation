# Reliability Testing

I evaluate reliability by observing how the hybrid connection behaves during controlled disruption, failover and recovery.

## Evaluation Areas

My reliability evaluation includes:

- tunnel disruption;
- failover to an available tunnel;
- Customer Gateway or strongSwan restart;
- data-plane interruption;
- tunnel recovery;
- restoration of preferred routing;
- dual-tunnel recovery;
- repeated behaviour where the evidence supports equivalent measurement.

## Relevant Evidence

I retain my Sprint 7 early failover evidence and five repeated-test records under `10-evidence/connectivity/sprint-07/`.

I retain my Sprint 11 controlled operational restart and fully quantified recovery evidence under `10-evidence/operations/sprint-11/`.

I retain my Sprint 17 route-source and recovery diagnostics under `10-evidence/reliability/sprint-17/`.

## Current Limitation

My published recovery dataset currently contains one fully quantified controlled recovery experiment.

I also retain five earlier Sprint 7 repeated failover logs. I will audit those records before deciding whether equivalent recovery metrics can be reconstructed defensibly.

I will not infer timing values that the retained logs do not support.

If the earlier records do not provide equivalent timing measurements, I will perform a small repeated controlled recovery experiment using continuous probes and a fixed observation method rather than manufacturing missing values.

## Statistical Interpretation

I will only calculate repeated-recovery statistics when I have genuinely comparable observations.

Until then, I treat the quantified recovery result as one controlled experimental observation rather than as a reliability distribution, service-level guarantee or availability claim.
