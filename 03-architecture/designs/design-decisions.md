# Architecture Design Decisions

## Scope and evidence status

This document records the architecture selected for the dissertation and the
implementation established by the reviewed repository. It is not a live AWS
inventory. Historical evidence is retained as originally recorded; later
corrections do not rewrite the experiment.

Reviewed baseline: `ea4e00dfe180170fcc255936a495f6b32e870396`.
The authoritative research questions are in
`01-project-planning/supervisor-meetings/Research_Questions.md`.

## ADR-001 - AWS Site-to-Site VPN

**Decision:** Use AWS Site-to-Site VPN to connect a simulated on-premises
environment to one AWS VPC.

**Rationale:** The service permits a practical, controlled hybrid-connectivity
experiment without provisioning a dedicated physical circuit.

**Boundary:** Direct Connect, multi-region and multi-cloud comparisons are
outside the implemented scope. No measured superiority over those alternatives
is claimed.

**Evidence:** `05-terraform/modules/vpn/main.tf` and
`10-evidence/connectivity/sprint-06/`.

**Research link:** RQ1-RQ4.

## ADR-002 - Simulated on-premises Customer Gateway

**Decision:** Use a VMware-hosted Ubuntu system running strongSwan as the
Customer Gateway.

**Rationale:** The local environment provides a controllable platform for
configuration, routing diagnostics and network measurement without using
production or employer infrastructure.

**Boundary:** The virtual laboratory and residential Internet transport are
not equivalent to a physical enterprise WAN.

**Evidence:** `04-lab-environment/vmware/ubuntu-customer-gateway/` and
`10-evidence/implementation/`.

**Research link:** RQ1-RQ3 and RQ5.

## ADR-003 - Dual VPN tunnels and static routing

**Decision:** Use the two AWS-provided tunnel endpoints and static route-based
connectivity through a Virtual Private Gateway.

**Implementation:** The VPN module sets `static_routes_only = true`, creates
the connection route for the simulated-site CIDR and adds the corresponding
private route-table route through the VGW.

**Boundary:** The presence of two tunnels does not establish application
availability or prove automatic failover. Control-plane state and end-to-end
traffic must be evaluated separately. BGP is not an implemented result.

**Evidence:** `05-terraform/modules/vpn/main.tf`,
`10-evidence/connectivity/sprint-07/` and
`10-evidence/reliability/sprint-17/`.

**Research link:** RQ1 and RQ2.

## ADR-004 - Terraform-managed AWS foundation

**Decision:** Maintain reusable VPC, VPN and EC2 Terraform modules with an
environment-specific root configuration.

**Implementation:** The VPC module defines public and private subnets, route
tables, an Internet Gateway, the baseline security group and an S3 Gateway
endpoint associated with the private route table. It does not define a NAT
Gateway. The EC2 module disables public IP association, requires IMDSv2 and
encrypts the root volume.

**Boundary:** Terraform validation and a successful plan are not proof that
every operational resource is currently deployed or drift-free. A reviewed
plan is required before any future infrastructure change.

**Evidence:** `05-terraform/environments/dissertation-lab/`,
`05-terraform/modules/vpc/main.tf`,
`05-terraform/modules/vpn/main.tf`,
`05-terraform/modules/ec2/main.tf` and
`10-evidence/terraform/`.

**Research link:** RQ3-RQ5.

## ADR-005 - Monitoring and operational visibility

**Decision:** Use AWS VPN metrics and logging, CloudWatch and VPC Flow Logs
to support operational observation and experimental diagnosis.

**Implementation status:** Monitoring evidence is retained from Sprint 8
and security evidence from Sprint 9. The reusable Terraform monitoring module
is reserved for future configuration. Existing manually or previously
provisioned resources must be reviewed before adding IaC resources.

**Boundary:** Do not claim that all monitoring is Terraform-managed. A
CloudWatch metric timestamp is not automatically an exact application outage
or recovery timestamp.

**Evidence:** `05-terraform/modules/monitoring/README.md`,
`10-evidence/monitoring/sprint-08/` and
`10-evidence/security/sprint-09/`.

**Research link:** RQ2, RQ3 and RQ5.

## ADR-006 - Evidence-driven evaluation

**Decision:** Keep historical evidence, processed datasets, statistical
outputs and dissertation figures distinguishable.

**Pipeline:** Retained evidence -> sanitisation where required -> integrity
and completeness checks -> Python parsing -> structured datasets ->
statistical analysis -> tables and figures -> dissertation interpretation.

**Boundary:** Sanitisation must preserve measurement values. Sensitive raw
material remains private. Current-tree publication checks do not remove
sensitive material from historical Git objects.

**Evidence:** `07-testing/RESULTS-INDEX.md`,
`10-evidence/SPRINT-INDEX.md`,
`06-automation/python/src/parse_results.py` and
`06-automation/python/src/analyse_results.py`.

**Research link:** RQ1-RQ5.

## ADR-007 - Automated validation and analysis rebuild

**Decision:** Validate the analysis code and the published evidence-to-result
pipeline automatically.

**Verified baseline:** The Python suite contains 36 passing tests. The
quality gate rebuilds analysis outputs and verifies six required CSV tables
and eight required PNG charts. Separate jobs validate Terraform formatting
and configuration, Ansible syntax and forbidden tracked-file patterns.

**Boundary:** These checks establish the tested properties of the committed
revision. They do not prove deployment correctness, complete security,
statistical validity of every interpretation or an executable infrastructure
rebuild. Historical Sprint 15 test counts remain historical evidence.

**Evidence:** `.github/workflows/dissertation-quality-gate.yml`,
`06-automation/python/tests/` and
`06-automation/python/tests/test_publication_integrity.py`.

**Research link:** RQ5, supporting RQ1-RQ4.

## ADR-008 - Recorded IPsec profile and cryptographic limitations

**Decision:** Describe the experimental IPsec profile as observed, rather
than replacing it with a preferred modern configuration.

**Recorded finding:** The operational evidence reviewed for the laboratory
shows IKEv1. IKEv2 and stronger profile selection remain potential
improvements. Exact negotiated algorithms, groups and timers must be
confirmed from retained configuration and logs before being stated as
experimental facts.

**Boundary:** A diagram containing IKEv2 or AES-256 does not establish that
those parameters were negotiated. Do not rewrite historical logs or assert
that the experiment used a different profile.

**Evidence:** `10-evidence/reliability/sprint-17/`,
`04-lab-environment/vmware/ubuntu-customer-gateway/` and the retained
VPN configuration evidence.

**Research link:** RQ3.

## ADR-009 - Private workload and explicit access controls

**Decision:** Use the private EC2 endpoint as the cloud-side measurement
target and define inbound test access explicitly.

**Implementation:** The reviewed VPC module permits ICMP, SSH TCP 22,
iperf3 TCP 5201 and iperf3 UDP 5201 from the simulated-site CIDR. It also
permits all outbound IPv4 traffic.

**Boundary:** The broad egress rule is a residual limitation. Private subnet
placement and selected security controls do not establish complete least
privilege or Zero Trust compliance.

**Evidence:** `05-terraform/modules/vpc/main.tf`,
`05-terraform/modules/ec2/main.tf` and
`10-evidence/security/sprint-09/`.

**Research link:** RQ3.

## ADR-010 - Route-source recovery and operational diagnosis

**Decision:** Preserve the distinction between tunnel establishment,
routing correctness and application reachability.

**Recorded finding:** Sprint 17 diagnosed a data-plane source-selection
problem despite a tunnel reporting UP. Persistent source-aware route
configuration was subsequently validated across a tunnel cycle.

**Boundary:** Environmental recovery, interrupted infrastructure replacement
and the route correction are not additional controlled failover trials.
Recovery statistics must come from the defined controlled dataset.

**Evidence:** `10-evidence/reliability/sprint-17/`, especially the
source-recovery and persistent-route validation records.

**Research link:** RQ2 and RQ5.

## ADR-011 - Reproducibility and mutable AMI selection

**Decision:** Record infrastructure inputs and review changes before
deployment.

**Recorded limitation:** The EC2 module selects Amazon Linux 2023 through
the mutable SSM `latest` parameter. A later resolution can change the AMI
and produce an unintended replacement in a Terraform plan.

**Improvement:** Preserve the historical finding, record the selected image
for each experiment and use a pinned or explicitly approved AMI for future
controlled rebuilds.

**Evidence:** `05-terraform/modules/ec2/main.tf` and
`10-evidence/operations/sprint-11/`.

**Research link:** RQ4 and RQ5.

## ADR-012 - Statistical and cost interpretation

**Decision:** Use the committed datasets and reproducible analysis code as
the numerical authority for the dissertation.

**Verified baseline:** The UDP extension contains 30 runs across two
tunnels, three offered rates and five repetitions per group. The existing
analysis pipeline produces latency, throughput, UDP, recovery and cost
summaries.

**Boundary:** The automated test count is not the experimental sample size.
Do not infer production capacity, a service-level guarantee or causality
from descriptive laboratory results. Cost observations and theoretical
monthly scenarios must be labelled separately.

**Evidence:** `07-testing/results/processed/`,
`07-testing/results/tables/`,
`10-evidence/performance/sprint-17/udp-jitter/` and
`06-automation/python/tests/test_publication_integrity.py`.

**Research link:** RQ1-RQ5.

## Deferred architecture work

The final diagrams and dissertation captions will be reconciled with the
approved manuscript after the technical, evidence and reference gates.
Existing Draw.io files and exports are preserved. No infrastructure change,
new experiment or deletion is authorised by this decision record.
