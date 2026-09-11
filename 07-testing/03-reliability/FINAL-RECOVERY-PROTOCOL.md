# Final Repeated Recovery Protocol

## Purpose

I use this protocol to strengthen the reliability evaluation in my dissertation by repeating the controlled strongSwan restart experiment with the same measurement method across five runs.

My Sprint 7 repeated failover tests confirmed repeated route transition and post-failover connectivity, but they did not continuously probe across the failure trigger. I therefore do not use those five logs to construct an interruption-time distribution.

The Sprint 11 controlled restart established the measurement approach I need: continuous ICMP probes at 200 ms intervals while I restart the simulated on-premises strongSwan customer gateway and observe recovery.

## Research Mapping

This experiment primarily supports RQ2 by measuring recovery behaviour after a controlled customer-gateway service disruption.

It also contributes to RQ4 by distinguishing application-visible interruption from complete control-plane recovery.

## Experimental Unit

One valid run consists of one controlled restart of the `strongswan-starter` service while continuous ICMP monitoring is active.

I will collect five valid runs.

I will not silently discard a failed or incomplete run. If a run is invalid, I will retain its diagnostic evidence, explain why it is invalid, and repeat it as a separately identified run if necessary.

## Fixed Parameters

I will use the following parameters for every valid run:

- continuous ICMP probing;
- 200 ms probe interval;
- 300 probes per run;
- five seconds of baseline probing before the restart;
- one controlled restart of `strongswan-starter`;
- 250 ms control-plane polling;
- 30 second control-plane recovery timeout;
- 30 second stabilization period between valid runs;
- the same simulated on-premises customer gateway;
- the same private AWS test endpoint;
- the same two-tunnel Site-to-Site VPN architecture;
- the same static-route preference with Tunnel 1 as the preferred path.

## Starting-State Requirement

Before each run, I require the strongSwan service to be active, both IKE states to be established, both child security associations to be installed, Tunnel 1 to be the preferred path, and short pre-run connectivity to succeed.

If any starting-state check fails, I will stop rather than run the experiment from a different baseline.

## Failure Trigger

The controlled failure trigger is:

`systemctl restart strongswan-starter`

I use the service restart because it reproduces the Sprint 11 controlled customer-gateway disruption without changing AWS infrastructure.

## Data-Plane Measurement

The data-plane measurement is continuous ICMP from the simulated on-premises customer gateway to the private AWS test endpoint at 200 ms intervals.

I retain sequence numbers and timestamps but sanitize laboratory addresses from publication evidence.

### Observable interruption

I define observable data-plane interruption as the longest consecutive sequence of missing ICMP replies multiplied by the 200 ms probe interval.

For example, three consecutive missing probes represent an observed interruption of approximately 600 ms.

This is a sampled observation rather than an exact outage duration.

With 300 probes at 200 ms intervals, I obtain a nominal continuous ICMP observation window of approximately 60 seconds. After the five-second baseline, this provides approximately 55 seconds of post-trigger data-plane observation. I use this longer window so that continuous probing normally spans the complete 30-second control-plane recovery polling period as well as the strongSwan restart itself.

### Packet loss

I calculate packet loss from the transmitted and received probe counts for each run.

## Control-Plane Measurement

I poll strongSwan every 250 ms after the restart command returns.

I define complete dual-tunnel control-plane recovery as the first poll where Tunnel 1 IKE, Tunnel 1 child SA, Tunnel 2 IKE and Tunnel 2 child SA are all restored.

I calculate complete control-plane recovery from the restart-initiation timestamp to the first poll that satisfies all four conditions.

The polling interval limits the precision of this measurement.

## Final-State Requirement

At the end of every valid run, I require both IKE security associations established, both child security associations installed, and Tunnel 1 restored as the preferred route.

### Post-recovery route restoration

I use the term post-recovery route restoration for the final return to Tunnel 1 as the preferred route. I do not report a separate failback-duration metric because this harness verifies the final selected route but does not timestamp the exact route transition back to Tunnel 1.

A run that does not restore the expected architecture is not treated as a valid recovery observation.

### Run validity

I treat a run as valid only when the predefined starting-state checks pass, the controlled restart completes, complete dual-tunnel control-plane recovery is observed within the configured timeout, the required evidence markers are present, the continuous ICMP evidence is retained, and the expected final architecture is restored.

I treat a run as invalid if a starting-state check fails, the remote experiment returns a non-zero exit code, complete dual-tunnel recovery is not observed within the timeout, required evidence is incomplete, or the expected final tunnel and routing state is not restored.

I will retain diagnostic evidence from an invalid run and record the reason for exclusion. I will not include an invalid run in the five comparable observations used for descriptive statistics. If I require a replacement run, I will retain the failed attempt and capture the replacement as a separately identified observation.

## Evidence

The harness writes publication-safe evidence to:

`10-evidence/reliability/final-recovery/`

I retain the run number, fixed parameters, restart timestamps, control-plane polls, complete-recovery timestamp, sanitized continuous ICMP evidence and final-state checks.

## Statistical Analysis

After I have five valid comparable observations, I will calculate descriptive statistics for observable data-plane interruption, packet loss and complete dual-tunnel control-plane recovery.

I will report the number of valid runs, minimum, maximum, mean, median, sample standard deviation, coefficient of variation where meaningful, and interquartile range where useful.

I will not introduce inferential significance testing merely to make the analysis appear more advanced.

## Methodological Limitations

I treat the measured interruption duration as an observation sampled at 200 ms intervals rather than an exact outage duration.

The 250 ms strongSwan polling interval limits the temporal precision of complete control-plane recovery.

The final repeated experiment contains five valid observations from one controlled laboratory environment. I therefore use descriptive statistics and do not generalise the measurements as production availability or universal AWS VPN behaviour.

The deliberate disruption is a restart of the simulated on-premises strongSwan service. It represents a controlled customer-gateway software disruption and does not reproduce every possible WAN, hardware, ISP or AWS-side failure mode.

I verify post-recovery route restoration to Tunnel 1 as a final-state condition, but I do not measure a separate failback duration because the exact route-transition timestamp is not captured.

## Relationship to Earlier Evidence

I retain Sprint 7 as repeated failover evidence.

I retain the Sprint 11 restart as the first quantified controlled recovery observation.

I treat this final repeated experiment as a separate repeated dataset because it uses a deliberately fixed protocol across all runs.

I will not retroactively reinterpret the Sprint 7 logs as equivalent measurements.

## Safety and Scope

This experiment does not create, modify or delete AWS resources.

It deliberately restarts only the local strongSwan service on the simulated on-premises customer gateway.

I will correlate the results with AWS-side monitoring separately where that adds value, but the validity of the local repeated dataset does not depend on adding a new AWS monitoring service.
