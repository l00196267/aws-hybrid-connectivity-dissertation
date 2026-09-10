# Architecture Design

I use this directory to maintain the architecture artefacts for my AWS hybrid connectivity dissertation.

## Implemented Architecture

My experimentally evaluated architecture connects a simulated on-premises environment to AWS through an AWS Site-to-Site VPN.

The implemented path is:

`VMware Ubuntu / strongSwan -> AWS Customer Gateway -> AWS Site-to-Site VPN -> two IPsec tunnels -> Virtual Private Gateway -> VPC -> private EC2 test host`

I use static routing between the simulated on-premises network and the AWS VPC.

I deliberately keep the evaluated architecture focused so that I can examine performance, reliability, security, cost and reproducibility without introducing services that do not directly support my research questions.

## Architecture Artefacts

I maintain architecture material across:

- `diagrams/` - Draw.io source diagrams and supporting diagram material;
- `designs/design-decisions.md` - architectural decisions and rationale;
- `IMPLEMENTATION-TRACEABILITY.md` - links between design, implementation and evidence;
- `exports/` - publication exports after visual review;
- `topology/` - reserved location for topology-specific material when required.

I distinguish source diagrams from final dissertation figures. Generated or locally exported diagrams are not automatically treated as final evidence. I will only use diagrams in the dissertation after I have visually reviewed them against the implemented architecture.

## Current Architecture Boundary

My validated current implementation uses:

- one simulated on-premises site;
- one Ubuntu strongSwan customer gateway;
- one AWS Customer Gateway representation;
- one Site-to-Site VPN connection;
- two AWS-managed IPsec tunnels;
- one Virtual Private Gateway;
- static routing;
- one AWS VPC;
- a private EC2 test host.

I do not claim Transit Gateway, dynamic BGP routing, Direct Connect, multi-region deployment or multi-cloud connectivity as part of the experimentally validated architecture.

## Future Architecture

I will treat larger architectures as future work unless I implement and experimentally evaluate them.

Planned future areas include:

- redundant customer-gateway devices;
- redundant WAN paths;
- dynamic routing with BGP;
- FRRouting integration;
- multiple on-premises sites;
- Transit Gateway-based aggregation;
- Site-to-Site VPN Concentrator where scale justifies it;
- Direct Connect with VPN backup;
- multi-cloud connectivity;
- disaster-recovery connectivity;
- expanded GitOps deployment controls.

I will clearly label these as proposed future architectures rather than presenting them as completed experimental work.
