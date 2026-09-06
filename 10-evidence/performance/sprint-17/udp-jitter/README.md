# Sprint 17 UDP Jitter and Packet-Loss Evidence

This directory contains publication-ready, sanitized iperf3 JSON
evidence from the controlled AWS Site-to-Site VPN UDP performance
experiment.

## Experimental Design

- VPN paths: Tunnel1 and Tunnel2
- UDP target rates: 10 Mbps, 50 Mbps and 100 Mbps
- Repetitions: 5 runs per rate per tunnel
- Duration: 10 seconds per run
- Total experimental measurements: 30

This gives the complete matrix:

`2 tunnels x 3 rates x 5 runs = 30 measurements`

## Measurement Source

Receiver-side `end.sum_received` is used as the authoritative iperf3
summary for:

- achieved throughput;
- jitter;
- lost packets;
- total packets;
- packet-loss percentage.

## Evidence Integrity

The original experimental JSON evidence is retained separately from
the publication-ready repository evidence.

The sanitization process preserves numeric experimental measurements
while removing publication-sensitive infrastructure identifiers from
string fields.

`S17-UDP-SANITIZATION-MANIFEST.csv` records both:

- SHA256 of each original raw evidence file; and
- SHA256 of each publication-ready sanitized file.

This provides traceability between original evidence and the
sanitized artefact without publishing the original infrastructure
identifiers.

## Processing Pipeline

The sanitized JSON evidence is validated using the same
`parse_udp_jitter()` parser covered by the automated Python test
suite.

The subsequent processing chain is:

sanitized JSON evidence
-> Python parser
-> processed CSV
-> descriptive statistics
-> dissertation tables and figures.
