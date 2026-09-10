# Final Hardening Plan

## Purpose

This document is the single working control point for completing the AWS hybrid
connectivity dissertation.

It records remaining technical gaps, documentation work, experimental decisions,
analysis improvements, reproducibility requirements, and future-work items.

The objective is to finish the dissertation efficiently without increasing scope
unless a new activity directly strengthens one or more research questions.

Baseline when this plan was created:

- Branch: `main`
- Baseline commit: `4bd0f0f19a272011e5c7348bddbd1f06741565d4`
- Core architecture already implemented and operational
- Site-to-Site VPN inventory: one VPN connection, two IPsec tunnels
- Routing mode: static
- AWS endpoint: Virtual Private Gateway
- Customer side: VMware Ubuntu customer gateway with strongSwan
- Transit Gateway: not used
- Multi-cloud deployment: not used

---

# 1. Scope Freeze

## Validated current architecture

The experimentally evaluated architecture remains:

VMware / Ubuntu / strongSwan
→ AWS Customer Gateway representation
→ AWS Site-to-Site VPN
→ two IPsec tunnels
→ Virtual Private Gateway
→ VPC
→ private EC2 test host.

Supporting implementation includes:

- Terraform
- Git and GitHub
- GitHub Actions
- Python parsing and analysis
- dataset validation
- statistical audit
- isolated evidence-to-results rebuild
- CloudWatch VPN telemetry and logs
- VPC Flow Logs
- Systems Manager access
- cost evidence
- performance evidence
- reliability evidence
- security evidence

## Scope rule

I will not add a new service merely to increase the number of AWS services.

I will only add a new implementation when it does at least one of the following:

1. close an identified research-method gap;
2. improve measurement quality;
3. improve reproducibility;
4. provide necessary operational evidence;
5. directly strengthen RQ1-RQ5.

---

# 2. Research Questions

## Main research question

How can AWS Site-to-Site VPN connectivity between a simulated on-premises data
centre and AWS be designed, implemented and evaluated across performance,
reliability, security and cost dimensions within a hybrid cloud environment?

## Evaluation dimensions

### RQ1 — Performance

Evaluate:

- latency;
- jitter;
- packet loss;
- TCP throughput;
- UDP throughput;
- behaviour across both VPN tunnels.

Status: STRONG — experimental evidence exists.

### RQ2 — Reliability

Evaluate:

- controlled tunnel disruption;
- data-plane interruption;
- failover behaviour;
- recovery;
- failback;
- repeated behaviour where evidence supports it.

Status: NEEDS FINAL HARDENING.

Primary gap:

The published recovery dataset currently contains one fully quantified controlled
recovery experiment.

Five earlier Sprint 7 repeated failover logs exist and must be audited before
deciding whether additional experiments are required.

### RQ3 — Security

Evaluate:

- encrypted hybrid connectivity;
- security groups;
- network ACLs;
- private EC2 placement;
- VPC Flow Logs;
- VPN logging;
- routing/source validation;
- Systems Manager access;
- selected Zero Trust principles;
- credential and evidence handling.

Status: STRONG, but final security-control synthesis is required.

### RQ4 — Trade-offs

Integrate:

- performance;
- resilience;
- security;
- cost;
- operational complexity;
- reproducibility.

Status: NEEDS CROSS-DIMENSIONAL SYNTHESIS.

### RQ5 — Reproducibility

Evaluate:

- Terraform;
- Git;
- GitHub Actions;
- Python automation;
- dataset contract;
- independent statistical audit;
- evidence provenance;
- isolated rebuild.

Status: VERY STRONG, with dependency hardening still required.

---

# 3. P0 — Mandatory Before New Experiments

I will complete these tasks first.

## P0.1 Documentation hardening

Status: IN PROGRESS

Known stale documentation includes:

- `03-architecture/README.md`
- `04-lab-environment/vmware/ubuntu-customer-gateway/README.md`
- `05-terraform/environments/dissertation-lab/README.md`
- `06-automation/README.md`
- `07-testing/README.md`
- `07-testing/06-reproducibility/README.md`

I will also review:

- performance navigation for Sprint 17 UDP evidence;
- reliability navigation for Sprint 17 recovery diagnostics;
- monitoring module wording;
- current architecture diagram inventory;
- current implementation-state descriptions.

I have already updated two documentation files locally, and they are still under
review:

- `01-project-planning/DOCUMENTATION-BACKLOG.md`
- `06-automation/python/README.md`

Acceptance criteria:

- no known obsolete 21/36-test statements;
- no implemented component described as merely planned;
- no claimed Terraform monitoring implementation that does not exist;
- current evidence locations are correctly linked;
- current architecture matches the implemented repository.

## P0.2 Python dependency reproducibility

Status: OPEN

Current explicit dependencies:

- pandas 2.2.1;
- matplotlib 3.8.4;
- pytest 9.1.1.

Known gap:

`python-dateutil` is required by the tested environment but is not explicitly
pinned.

Planned action:

- review dependency strategy;
- explicitly declare required dependency if appropriate;
- run full Python tests;
- run isolated rebuild;
- run GitHub Actions quality gate.

## P0.3 Repository navigation and empty-directory review

Status: OPEN

Detected empty project directories include:

- `01-project-planning/gantt`
- `02-literature-review/notes`
- `02-literature-review/papers`
- `03-architecture/exports/svg`
- `03-architecture/topology`
- `04-lab-environment/screenshots`
- `05-terraform/monitoring`
- `05-terraform/networking`
- `05-terraform/vpn`
- `08-dissertation/final`
- `10-evidence/cost`
- `10-evidence/logs`
- `10-evidence/videos`
- `10-evidence/writing/sprint-16`

Rule:

I will not fabricate evidence simply to populate empty directories.

During final cleanup, I will ensure that each directory is:

- retained with an explicit purpose;
- documented;
- used by genuine work; or
- removed if obsolete and safe to remove.

---

# 4. P1 — Reliability Hardening

Status: OPEN

I consider this the most important remaining experimental improvement.

## Existing evidence

Five Sprint 7 repeated failover records exist.

A later controlled recovery experiment provides quantified:

- packet transmission;
- packet reception;
- packet loss;
- data-plane interruption;
- complete dual-tunnel recovery.

## Step 1 — audit existing repeated runs

I will audit all five Sprint 7 repeated tests.

I will determine whether equivalent quantities can be defensibly reconstructed from
each run.

I will not manufacture timing values from incomplete logs.

## Decision gate

If the five existing runs provide equivalent measurements:

- derive descriptive repeated-recovery statistics;
- retain limitations.

If they do not:

I will perform a small new controlled recovery experiment.

Preferred design:

- same failure trigger;
- same recovery definition;
- continuous probes;
- fixed sampling interval;
- identical capture method;
- minimum five valid runs.

Potential metrics:

- interruption duration;
- failover success;
- packet loss;
- complete tunnel recovery;
- failback;
- min;
- max;
- mean;
- median;
- standard deviation;
- coefficient of variation;
- IQR where meaningful.

I will not make inferential significance claims where the experimental design does not support them.

---

# 5. P1 — Monitoring and Operational Evidence

Status: PARTIALLY COMPLETE

## Already validated

Existing Sprint 8 evidence includes:

- Site-to-Site VPN logging;
- CloudWatch log group;
- 30-day retention;
- Tunnel 1 logging;
- AWS VPN telemetry;
- tunnel failure visibility;
- tunnel recovery visibility;
- DPD visibility;
- IKE Phase 1 visibility;
- IPsec Phase 2 visibility;
- NAT-T visibility;
- correlation with local strongSwan state.

## Native AWS VPN monitoring

Relevant VPN metrics include:

- `TunnelState`;
- `TunnelDataIn`;
- `TunnelDataOut`.

Important methodological distinction:

CloudWatch tunnel byte metrics are AWS-side tunnel telemetry.

iperf3 measurements represent application/data-plane test performance.

Do not treat the two as equivalent measurements.

## Remaining monitoring check

I will perform a read-only inventory for:

- VPN TunnelState alarms;
- SNS notification integration;
- VPN dashboards;
- existing CloudWatch metrics/configuration.

Potential small implementation:

I will add a TunnelState alarm only if it is absent and materially strengthens
operational resilience evidence.

## CloudWatch Network Monitor

Status: OPTIONAL DECISION GATE

Potential value:

AWS-managed observation of network latency and packet loss across the hybrid path.

I will use it only if it provides independent measurement value during the final reliability
experiment.

I will not add it solely to increase the number of services used.

---

# 6. P1 — Data Analysis Enhancement

Status: OPEN

The current pipeline already provides:

- deterministic parsing;
- dataset validation;
- publication-integrity tests;
- independent statistical recalculation;
- isolated rebuild;
- generated result tables and figures.

The main remaining requirement is stronger analytical synthesis.

## Cross-dimensional analytical table

I will create a dissertation-level comparison covering:

- latency;
- TCP 64 MiB;
- TCP 256 MiB;
- UDP 10 Mbps;
- UDP 50 Mbps;
- UDP 100 Mbps;
- jitter;
- packet loss;
- recovery;
- cost.

Candidate fields:

- Tunnel 1 statistic;
- Tunnel 2 statistic;
- absolute difference;
- relative difference where meaningful;
- variability;
- sample size;
- interpretation;
- limitation;
- research-question mapping.

## Statistical discipline

I will not introduce hypothesis tests merely to make the analysis appear more
advanced.

Current sample sizes and sequential experimental design require cautious
descriptive interpretation.

I will not make unsupported causal claims.

---

# 7. P1 — Cost and FinOps

Status: OPEN

## Layer 1 — measured AWS cost

I will keep the existing measured laboratory billing period unchanged.

I will not mix later screenshots or forecast values into the validated August dataset.

## Layer 2 — normalized AWS scenario

I will create a clearly labelled theoretical monthly scenario using published AWS prices
and a fixed monthly-hour assumption.

I will clearly separate:

- VPN hourly charge;
- public IPv4 charges;
- relevant data transfer;
- EC2 where applicable;
- monitoring where applicable.

## Layer 3 — provider comparison

I will create a theoretical provider-pricing comparison.

Candidate comparison:

AWS Site-to-Site VPN
versus
Google Cloud HA VPN.

Rules:

- use official provider pricing as primary evidence;
- state retrieval date;
- state region;
- state architecture assumptions;
- normalize the comparison period;
- do not describe this as an experimental multi-cloud benchmark;
- no GCP resources need to be deployed.

## FinOps evidence

Potential supplementary evidence:

- AWS Billing and Cost Management dashboards;
- Cost Explorer;
- Free Tier context;
- forecast clearly labelled as forecast.

FinOps Agent may be discussed only as supplementary/current tooling if relevant.

I will not use it as the authority for my validated dissertation cost results.

---

# 8. P1 — Security and Well-Architected Evaluation

Status: OPEN

I will create a final security-control matrix.

Candidate control categories:

- network segmentation;
- private subnet placement;
- encryption in transit;
- tunnel authentication;
- security groups;
- NACLs;
- VPC Flow Logs;
- VPN logging;
- Systems Manager;
- IMDSv2;
- encrypted EC2 root storage;
- least-privilege considerations;
- secret handling;
- monitoring;
- operational recovery.

I will map the implemented controls to appropriate AWS Well-Architected principles.

Separate:

- implemented;
- experimentally verified;
- observed;
- recommended;
- future hardening.

I will not claim controls that I did not implement.

---

# 9. Research and Source Traceability

Status: OPEN

## Tier A — primary / authoritative sources

I will prioritise:

- AWS documentation;
- Google Cloud documentation;
- HashiCorp documentation;
- standards;
- peer-reviewed academic literature.

## Tier B — official engineering examples

Examples:

- AWS Samples `vpn-gateway-strongswan`;
- AWS Elastic Disaster Recovery with Site-to-Site VPN.

I will use these sources to discuss implementation patterns and architecture.

## Tier C — industry implementation references

Examples:

- Cloud Posse Terraform VPN module;
- Spotify AWS/Google hybrid VPN module.

I will use these as engineering comparisons rather than as academic authorities.

## Tier D — contextual/community material

Examples:

- course material;
- personal GitHub labs;
- archived experimental repositories.

I will use these cautiously and never as the sole support for important claims.

---

# 10. Future Architecture

Status: FUTURE — NOT EXPERIMENTALLY EVALUATED

I will present future work as planned evolution rather than unfinished current work.

## Stage A — redundant customer gateways

Possible design:

- two independent customer gateway devices;
- redundant WAN connectivity;
- multiple VPN connections.

Purpose:

reduce customer-side single points of failure.

## Stage B — dynamic routing

Possible design:

- strongSwan;
- FRR;
- BGP;
- dynamic route exchange.

Compare with current static-routing implementation.

## Stage C — multi-site hybrid networking

Possible design:

- Site A;
- Site B;
- Site C;
- centralized routing;
- Transit Gateway or another appropriate aggregation architecture.

## Stage D — large-scale VPN aggregation

I will evaluate services such as Site-to-Site VPN Concentrator where the architecture and
supported scale justify their use.

I do not require this for my present single-site implementation.

## Stage E — Direct Connect

Future comparison:

- Site-to-Site VPN;
- Direct Connect;
- VPN backup for Direct Connect;
- cost;
- resilience;
- performance;
- operational complexity.

I will not deploy Direct Connect as part of this dissertation.

## Stage F — multi-cloud

Potential architecture:

on-premises
→ AWS
and
→ Google Cloud.

Possible future topics:

- HA VPN;
- BGP;
- routing policy;
- failover;
- cross-cloud cost;
- Terraform multi-provider automation.

I do not claim that I performed a multi-cloud experiment.

## Stage G — disaster recovery

Potential use:

Hybrid VPN as transport supporting:

- AWS Elastic Disaster Recovery;
- replication;
- recovery testing;
- private service endpoints.

Not part of the current experimental scope.

## Stage H — GitOps evolution

Potential workflow:

Terraform change
→ feature branch
→ pull request
→ review
→ CI validation
→ approved deployment
→ drift detection.

Current repository already implements part of this lifecycle through Git,
Terraform and GitHub Actions, but full continuous delivery is not claimed.

---

# 11. Explicitly Out of Current Scope

I will not implement the following during final hardening unless new evidence demonstrates a direct
research requirement:

- Transit Gateway migration;
- VPN Concentrator migration;
- AWS Cloud WAN;
- Client VPN;
- IAM Identity Center rollout;
- Security Hub rollout;
- Internet Monitor;
- CloudWatch RUM;
- Application Signals;
- Database Insights;
- IoT SiteWise;
- Timestream;
- Route 53 application health architecture;
- Prometheus;
- Grafana;
- multi-region deployment;
- Direct Connect deployment;
- Google Cloud deployment;
- AWS Elastic Disaster Recovery deployment.

I may discuss these as alternatives or future work where relevant.

---

# 12. Completion Gates

## Gate 1 — Repository documentation

- [ ] stale README material corrected
- [ ] documentation backlog current
- [ ] architecture documentation current
- [ ] lab documentation current
- [ ] testing documentation current
- [ ] evidence navigation current

## Gate 2 — Reproducibility

- [ ] dependency declaration reviewed
- [ ] full Python tests pass
- [ ] isolated rebuild passes
- [ ] GitHub Actions passes

## Gate 3 — Reliability

- [ ] five Sprint 7 repeated logs audited
- [ ] decision on new recovery experiment recorded
- [ ] repeated recovery data produced if required
- [ ] reliability statistics updated if justified

## Gate 4 — Monitoring

- [ ] CloudWatch alarm inventory complete
- [ ] VPN monitoring design documented
- [ ] TunnelState alarm decision recorded
- [ ] Network Monitor decision recorded

## Gate 5 — Analysis and cost

- [ ] cross-dimensional analysis complete
- [ ] cost analysis strengthened
- [ ] normalized AWS scenario complete
- [ ] theoretical provider comparison complete
- [ ] FinOps supplementary evidence classified

## Gate 6 — Security and research traceability

- [ ] security-control matrix complete
- [ ] Well-Architected assessment complete
- [ ] authoritative references verified
- [ ] source-to-chapter traceability complete
- [ ] future architecture documented

## Gate 7 — Technical freeze

- [ ] repository cleanup reviewed
- [ ] no accidental secrets
- [ ] no obsolete technical claims
- [ ] final full tests pass
- [ ] final independent rebuild passes
- [ ] final GitHub Actions passes
- [ ] results frozen

## Gate 8 — Dissertation production

I will complete the following only after the technical freeze:

- [ ] final figures reviewed visually
- [ ] dissertation Word document corrected
- [ ] results chapter finalized
- [ ] analysis/discussion finalized
- [ ] conclusions finalized
- [ ] limitations finalized
- [ ] future work finalized
- [ ] references finalized
- [ ] appendices finalized
- [ ] presentation prepared
- [ ] video prepared if required

---

# 13. Fastest Completion Order

I will work in this order:

1. documentation hardening;
2. dependency reproducibility;
3. Sprint 7 reliability audit;
4. monitoring inventory;
5. required final recovery measurements, if any;
6. cross-dimensional analysis;
7. cost and provider comparison;
8. security and Well-Architected synthesis;
9. research/reference traceability;
10. future architecture;
11. repository cleanup;
12. final tests/rebuild/CI;
13. figures;
14. Word dissertation;
15. presentation/video.

I will not start a later phase when an earlier technical dependency could invalidate it.

---

# 14. Change Control

For every remaining change, I will:

1. inspect;
2. define scope;
3. protect unrelated work;
4. make the smallest justified change;
5. test locally;
6. review evidence;
7. stage only reviewed files;
8. commit;
9. push;
10. verify CI.

I will never use broad clean/reset/restore operations against the current working tree.

I will not modify AWS infrastructure without:

1. read-only inventory;
2. purpose;
3. expected research value;
4. cost consideration;
5. implementation plan;
6. explicit approval.

---

# Current Priority

CURRENT WORKSTREAM: Gate 1 — Repository Documentation Hardening

NEXT ACTION:

I will review and correct the stale README set while preserving my existing dissertation,
chart, evidence and architecture work.

I will not begin new AWS experiments until I complete Gate 1 and Gate 2.