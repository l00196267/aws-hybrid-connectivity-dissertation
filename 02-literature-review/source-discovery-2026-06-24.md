# Source Discovery Capture - 2026-06-24

Context: Saved from Willian's Telegram source-gathering message on 2026-06-24.

Dissertation topic: Hybrid data centre-to-cloud connectivity, focusing on AWS Site-to-Site VPN and AWS Direct Connect across performance, reliability, security, and cost dimensions.

Reported source batch size: 227 sources.

## Priority Use

Use this note as a source-discovery reference, not as final bibliography. Before citing in the dissertation, verify each item from the primary source, capture the publication date/version, and convert to the required ATU citation style.

Recommended source priority:

1. Primary standards and official guidance: AWS documentation, NIST publications, IETF RFCs, Linux man pages, HashiCorp documentation.
2. Peer-reviewed or academic work: IEEE, USENIX, ACM, Springer, arXiv where appropriate.
3. Practitioner articles and calculators: useful for comparison and cost context, but cite cautiously.

## AWS Direct Connect Pricing and Cost

Added official AWS data transfer pricing source from Willian on 2026-06-24:

- Amazon EC2 On-Demand Pricing - Data Transfer - Amazon Web Services
- URL: https://aws.amazon.com/ec2/pricing/on-demand/#Data_Transfer
- Verified section: Data Transfer.
- Key details captured on 2026-06-24: AWS states the listed pricing is based on data transferred in to and out of Amazon EC2; Data Transfer Out rate tiers aggregate usage across services including EC2, S3, Glacier, RDS, Redshift, SageMaker, SES, SimpleDB, SQS, SNS, DynamoDB, Storage Gateway, CloudShell, and CloudWatch Logs; AWS customers receive 100 GB of free data transfer out to the internet each month across AWS services and regions, excluding China and GovCloud; customers transferring more than 500 TB/month are directed to contact AWS.
- Dissertation use: primary source for internet data transfer assumptions in VPN and Direct Connect cost modelling.

Search query:

```text
AWS Direct Connect dedicated connection port hour pricing 1 Gbps 10 Gbps
```

Candidate sources:

- Dedicated Network Connection - AWS Direct Connect Pricing - Amazon Web Services - amazon.com
- AWS Direct Connect Pricing: A Complete Guide - cloudzero.com
- AWS Direct Connect Pricing Calculator - Ports, DTO, and SiteLink Cost Estimator - Cloud Burn - cloudburn.io
- AWS Direct Connect FAQ - Amazon Web Services - amazon.com
- Introduction to AWS Direct Connect: Benefits, Locations, Pricing - stormit.cloud
- Direct Connect Cost Calculator - CalcBee - calcbee.com
- New: Gigabit Connectivity Options for AWS Direct Connect - Amazon Web Services - amazon.com
- AWS Direct Connect Pricing & Savings Guide - pump.co
- Dedicated Direct Connect connections - AWS Direct Connect - amazon.com
- AWS Direct Connect Pricing 2026: Real Costs, Plans & Alternatives - xpay.sh

Related query:

```text
AWS Direct Connect pricing port hours data transfer out Europe pricing
```

Candidate sources:

- Dedicated Network Connection - AWS Direct Connect Pricing - amazon.com
- AWS Direct Connect Pricing: A Complete Guide - cloudzero.com
- AWS Direct Connect Pricing Calculator - Cloud Burn - cloudburn.io
- Overview of Data Transfer Costs for Common Architectures - AWS Architecture Blog - amazon.com
- How Much Does AWS Data Transfer Cost? Rates + Fixes - amnic.com
- AWS Data Transfer Costs: Pricing Guide and How To Reduce Them - cloudzero.com
- AWS Direct Connect Pricing & Savings Guide - pump.co
- Introduction to AWS Direct Connect - stormit.cloud
- AWS Direct Connect FAQ - amazon.com
- AWS Direct Connect Gateway data transfer outbound rules - megaport.com

Dissertation relevance:

- Cost comparison between managed VPN and dedicated connectivity.
- Port-hour charges for 1 Gbps and 10 Gbps Direct Connect.
- Data transfer out pricing in European regions.

## AWS Site-to-Site VPN Operation, DPD, Routing, and Redundancy

Search query:

```text
AWS Site-to-Site VPN DPD timeout default seconds documentation
```

Candidate sources:

- AWS Site-to-Site VPN tunnel initiation options - amazon.com
- Configure tunnel options for AWS Site-to-Site VPN - amazon.com
- Site to site VPN tunnel state up and down - AWS re:Post - repost.aws
- VpnTunnelOptionsSpecification - Amazon EC2 API Reference - amazon.com
- AWS Site-to-Site VPN User Guide - amazon.com
- aws-site-to-site-vpn-user-guide/doc_source/VPNTunnels.md - awsdocs - github.com
- ModifyVpnTunnelOptionsSpecification - Amazon EC2 API Reference - amazon.com
- AWS VPN site-to-site troubleshooting - DEV Community - dev.to
- AWS Site-to-Site VPN - Medium article
- modify_vpn_tunnel_options - Boto3 documentation - amazonaws.com

Search query:

```text
AWS Site-to-Site VPN dynamic routing BGP failover two tunnels redundancy documentation
```

Candidate sources:

- Redundant AWS Site-to-Site VPN connections for failover - amazon.com
- Resilience in AWS Site-to-Site VPN - amazon.com
- AWS Site-to-Site VPN routing options - amazon.com
- Downloadable dynamic routing configuration files for AWS Site-to-Site VPN customer gateway device - amazon.com
- Static and dynamic routing in AWS Site-to-Site VPN - amazon.com
- AWS Transit Gateway + AWS Site-to-Site VPN - Amazon VPC Connectivity Options - amazon.com
- AWS Site-to-Site VPN User Guide - amazon.com
- How to Configure VPN Redundancy with Dual Tunnels - oneuptime.com
- AWS Site-to-site VPN static routing and Virtual Private Gateway failover - AWS re:Post - repost.aws
- AWS Site-to-Site VPN - Amazon VPC Connectivity Options - amazon.com

Dissertation relevance:

- Explains tunnel lifecycle behaviour, DPD, and tunnel initiation.
- Supports reliability and failover discussion.
- Helps justify dynamic routing with BGP and dual tunnel redundancy.

## AWS VPN Throughput and Performance Limits

Added official AWS pricing source from Willian on 2026-06-24:

- AWS VPN Pricing - Cloud VPN - Amazon Web Services
- URL: https://aws.amazon.com/vpn/pricing/#AWS_Site-to-Site_VPN_and_Accelerated_Site-to-Site_VPN_Connection_Pricing
- Verified section: AWS Site-to-Site VPN and Accelerated Site-to-Site VPN Connection Pricing.
- Key details captured on 2026-06-24: AWS lists 5 Gbps Site-to-Site VPN connection pricing at $0.60/hr per 5 Gbps connection where supported; Site-to-Site VPN Concentrator at $1.95/hr plus $0.01/hr per connected VPN connection; Accelerated Site-to-Site VPN adds Global Accelerator hourly charges and Data Transfer Premium fees; standard data transfer out and public IPv4 charges can also apply.
- Dissertation use: primary pricing reference for VPN cost model and comparison against Direct Connect.

Added official AWS Global Accelerator pricing source from Willian on 2026-06-24:

- AWS Global Accelerator Pricing - Amazon Web Services
- URL: https://aws.amazon.com/global-accelerator/pricing/
- Verified section: AWS Global Accelerator pricing.
- Key details captured on 2026-06-24: AWS charges for each provisioned accelerator and traffic in the dominant direction through the accelerator; each enabled or disabled accelerator has a fixed hourly fee of $0.025 until deleted; Data Transfer-Premium is charged per GB and depends on AWS Region source and AWS edge location destination; the DT-Premium fee is in addition to normal EC2 Data Transfer Out charges; standard public IPv4 address charges apply to IPv4 addresses used with accelerators.
- Dissertation use: required source for the additional cost component of Accelerated Site-to-Site VPN.

Search query:

```text
AWS Site-to-Site VPN single tunnel maximum throughput 1.25 Gbps 140000 packets per second Large Bandwidth Tunnels 5 Gbps Transit Gateway
```

Candidate sources:

- Introducing AWS Site-to-Site VPN 5 Gbps Tunnels to support high throughput workloads - AWS Networking & Content Delivery Blog - amazon.com
- Tunnel options for your AWS Site-to-Site VPN connection - amazon.com
- Scaling VPN throughput using AWS Transit Gateway - AWS Networking & Content Delivery Blog - amazon.com
- AWS Site-to-Site VPN quotas - amazon.com
- What is AWS Site-to-Site VPN? - amazon.com
- Configure tunnel options for AWS Site-to-Site VPN - amazon.com
- AWS Client VPN bandwidth limits - AWS re:Post - repost.aws
- AWS VPN FAQs - amazon.com
- AWS Site-to-Site VPN, choosing the right options to optimize performance - AWS Networking & Content Delivery Blog - amazon.com
- AWS Site-to-Site VPN now supports modifying tunnel bandwidth on existing VPN connections - AWS - amazon.com

Related query:

```text
AWS Site-to-Site VPN documentation IKEv2 single tunnel throughput 1.25 Gbps
```

Candidate sources:

- Configure tunnel options for AWS Site-to-Site VPN - amazon.com
- Tunnel options for your AWS Site-to-Site VPN connection - amazon.com
- Introducing AWS Site-to-Site VPN 5 Gbps Tunnels - amazon.com
- AWS Site-to-Site VPN User Guide - amazon.com
- AWS Site-to-Site VPN, choosing the right options to optimize performance - amazon.com
- What is AWS Site-to-Site VPN? - amazon.com
- AWS VPN FAQs - amazon.com
- Site-to-Site VPN - AWS re:Post - repost.aws
- Active-Active VPN Site-to-Site Configuration to AWS - AWS re:Post - repost.aws
- AWS Site-to-Site VPN tunnel initiation options - amazon.com

Dissertation relevance:

- Supports performance limit assumptions for baseline Site-to-Site VPN.
- Helps frame the difference between default VPN tunnels and large bandwidth tunnel options.
- Useful when designing iperf3 throughput tests and discussing bottlenecks.

## Direct Connect Versus VPN Performance

Search query:

```text
AWS Direct Connect consistent low latency vs VPN public internet documentation statement
```

Candidate sources:

- AWS Direct Connect vs VPN: Key Differences - awsforengineers.com
- Understanding AWS Direct Connect vs Internet VPN - PacketFabric - packetfabric.com
- PERF04-BP03 Choose appropriate dedicated connectivity or VPN for your workload - AWS Well-Architected Performance Efficiency Pillar - amazon.com
- Performance - Hybrid Connectivity - amazon.com
- AWS Direct Connect vs VPN: Performance, Security & Cost - stormit.cloud
- AWS Direct Connect FAQ - amazon.com
- Performance efficiency pillar - Hybrid Networking Lens - amazon.com
- AWS Direct Connect + AWS Site-to-Site VPN - Amazon VPC Connectivity Options - amazon.com
- AWS Direct Connect vs VPN: In-Depth Comparison - phoenixnap.com
- AWS Direct Connect - Amazon VPC Connectivity Options - amazon.com

Search query:

```text
AWS Site-to-Site VPN vs Direct Connect performance comparison academic study
```

Candidate sources:

- AWS Direct Connect vs VPN: Performance, Security & Cost - stormit.cloud
- Compare AWS Direct Connect vs AWS Site-to-Site VPN in 2026 - slashdot.org
- Site-To-Site VPNs vs Direct Connect: Which One To Choose? - checkpoint.com
- AWS Direct Connect vs Site-to-Site VPN: Which to Choose? - teleglobals.com
- What is the difference between AWS Direct Connect and VPN? - CloudCuddler
- Matchups: Direct Connect vs VPN with Accelerated Site-to-Site VPN - swiftorial.com

Dissertation relevance:

- Supports comparison of deterministic private connectivity versus encrypted public internet connectivity.
- Useful for the performance and cost trade-off chapter.
- Academic evidence may be limited; treat vendor and practitioner comparisons as contextual, not definitive.

## Route 53 Resolver and Hybrid DNS

Search query:

```text
Route 53 Resolver endpoint 10000 queries per second per IP address ENI AWS documentation
```

Candidate sources:

- Route 53 Resolver endpoints and forwarding rules - Hybrid Cloud DNS Options for Amazon VPC - amazon.com
- Quotas - Amazon Route 53 - AWS Documentation - amazon.com
- Integrating your Directory Service DNS resolution with Amazon Route 53 Resolvers - AWS Blog - amazon.com
- Optimize costs for Route 53 resolver endpoints - AWS re:Post - repost.aws
- DNS - Building a Scalable and Secure Multi-VPC AWS Network Infrastructure - amazon.com
- Handling over 10,000 DNS queries per second with Route 53 Resolver - AWS re:Post - repost.aws
- Default throttling of incoming and outgoing requests on Elastic IP and DNS query/IP address - AWS re:Post - repost.aws
- Monitoring Route 53 VPC Resolver endpoints with Amazon CloudWatch - amazon.com
- Resolver endpoint scaling - Amazon Route 53 - amazon.com
- Route 53 Resolver and on-premises DNS servers - AWS re:Post - repost.aws

Dissertation relevance:

- Useful for hybrid DNS design constraints.
- Supports discussion of resolver endpoint scaling and query-per-second limitations.
- Relevant to architecture design if simulating on-premises to AWS name resolution.

## Standards and Security Foundations

Added official AWS security documentation source from Willian on 2026-06-24:

- AWS PrivateLink for AWS Organizations - AWS Organizations User Guide
- URL: https://docs.aws.amazon.com/organizations/latest/userguide/orgs_security_privatelink.html
- Verified section: AWS PrivateLink for AWS Organizations.
- Key details captured on 2026-06-24: AWS Organizations can be accessed from within a VPC through interface VPC endpoints without crossing the public internet; interface endpoints are represented by one or more ENIs with private IP addresses in VPC subnets; requests from the VPC to AWS Organizations over interface endpoints stay on the Amazon network; this PrivateLink support is only available in us-east-1 and does not support TLS 1.1.
- Dissertation use: supports security and governance discussion around private service access, management-plane connectivity, and reducing exposure to the public internet.

Search query:

```text
NIST SP 800-77 guide to IPsec VPNs revision
```

Candidate sources:

- NIST SP 800-77 Rev. 1, Guide to IPsec VPNs - nist.gov
- NIST Special Publication 800-77 Revision 1 Guide to IPsec VPNs - nist.gov
- NIST Revises Guide to IPsec VPNs: SP 800-77 Revision 1 - nist.gov
- NIST SP 800-77 Rev. 1 withdrawn page - nist.gov
- Guide to IPsec VPNs - NIST - nist.gov
- NIST Revises Guide to IPsec VPNs: SP 800-77 Rev 1 - CSRC - nist.gov
- SP 800-77 mirror references - nist.rip
- Draft SP 800-77 Rev. 1 - nist.gov

Search query:

```text
RFC 7296 IKEv2 Internet Key Exchange
```

Candidate sources:

- RFC 7296 - Internet Key Exchange Protocol Version 2 - ietf.org
- RFC 7296 - Internet Key Exchange Protocol Version 2 - rfc-editor.org
- RFC 7296 - RFC Editor - rfc-editor.org
- RFC 7296 reference mirrors and translations
- Minimal IKE and post-quantum cryptography related paper - arxiv.org

Search query:

```text
RFC 4301 Security Architecture Internet Protocol IPsec
```

Candidate sources:

- RFC 4301 - Security Architecture for the Internet Protocol - ietf.org
- RFC 4301 - Security Architecture for IPsec - rfc-editor.org
- RFC 4301 reference mirrors

Search query:

```text
NIST SP 800-207 Zero Trust Architecture publication
```

Candidate sources:

- Zero Trust Architecture: NIST Publishes SP 800-207 - nist.gov
- NIST SP 800-207A, A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Cloud Environments - nist.gov
- NIST SP 800-207 Zero Trust Architecture - nist.gov
- NIST and Zero Trust: What is SP 800-207 - youattest.com
- What is the NIST SP 800-207 cybersecurity framework? - cyberark.com
- NIST SP 800-207 Zero Trust Architecture - nist.gov
- NIST SP 800-207 discussion references
- Palo Alto Networks overview of NIST SP 800-207

Dissertation relevance:

- IPsec and IKEv2 standards underpin Site-to-Site VPN design.
- NIST guidance can support security architecture and risk discussion.
- Zero Trust sources can be used carefully if the dissertation discusses identity, least privilege, or segmentation around hybrid connectivity.

## AWS Architecture and Governance Guidance

Search query:

```text
AWS Well-Architected Hybrid Networking Lens whitepaper
```

Candidate sources:

- Hybrid Networking Lens - AWS Well-Architected Framework - amazon.com
- AWS Whitepaper Hybrid Networking Lens - amazon.com
- Hybrid Networking Lens - amazon.com
- General design principles for hybrid networking - amazon.com
- New and Updated AWS Well-Architected Lenses - amazon.com
- The pillars of the Well-Architected Framework - Hybrid Networking Lens - amazon.com
- Reliability - Hybrid Networking Lens - amazon.com
- Infrastructure protection - Hybrid Networking Lens - amazon.com
- Hybrid Networking Lens - AWS Well-Architected Framework - amazon.com
- Definition - Hybrid Networking Lens - amazon.com

Search query:

```text
CIS Amazon Web Services Foundations Benchmark
```

Candidate sources:

- CIS Amazon Web Services Benchmarks - cisecurity.org
- CIS AWS Foundations Benchmark in Security Hub CSPM - amazon.com
- CIS Amazon Web Services Foundations Benchmark - awsstatic.com
- NCP Checklist CIS Amazon Web Services Foundations Benchmark - nist.gov
- What Are CIS Benchmarks? - AWS - amazon.com
- CIS AWS Benchmark v1.4.0 - AWS Audit Manager - amazon.com
- CIS AWS Benchmark v1.2.0 - AWS Audit Manager - amazon.com
- Amazon Web Services - cisecurity.org
- aws-cis-security-benchmark GitHub tool - github.com

Dissertation relevance:

- Well-Architected Hybrid Networking Lens can frame the architecture evaluation.
- CIS AWS Foundations can support baseline account security controls, but it is broader than connectivity.

## Academic and Experimental Performance Sources

Search query:

```text
BGP convergence time measurement IEEE failover seconds study
```

Candidate sources:

- Improving BGP Convergence Through Consistency Assertions - Dan Pei - ucdavis.edu
- Convergence Time Analysis of Border Gateway Protocol Using GNS3 - IEEE Xplore - ieee.org
- An Experimental Analysis of BGP Convergence Time - ResearchGate
- An experimental analysis of BGP convergence time - IEEE Xplore - ieee.org
- Feasibility study on distributed simulations of BGP - arxiv.org
- Characterization of BGP Recovery Time under Large-Scale Failures - ResearchGate
- Real-time model and convergence time of BGP - IEEE Xplore - ieee.org
- BGP convergence time improvement - Cisco Community - cisco.com
- The research of BGP convergence time - IEEE Xplore - ieee.org

Search query:

```text
Uta 2020 "Is Big Data Performance Reproducible in Modern Cloud Networks" NSDI repetitions confidence intervals
```

Candidate sources:

- When Should I Run My Application Benchmark? - arxiv.org
- Is Big Data Performance Reproducible in Modern Cloud Networks? - USENIX - usenix.org
- Is big data performance reproducible in modern cloud networks? - Vrije Universiteit Amsterdam - vu.nl
- Is Big Data Performance Reproducible in Modern Cloud Networks? - UCSC - ucsc.edu
- NSDI 2019 proceedings - ACM
- NSDI 2020 presentation - YouTube
- Related benchmark variability technical report - arxiv.org

Search query:

```text
IPsec VPN throughput performance evaluation IEEE paper
```

Candidate sources:

- Experimental performance evaluation of VPN implemented with strongSwan client and Cisco IOS IPSec gateway - IEEE Xplore - ieee.org
- IPSec: Performance Analysis and Enhancements - IEEE Xplore - ieee.org
- Implementation and performance evaluation of IPSec VPN based on netfilter - Springer
- Technical comparison analysis of encryption algorithm on site-to-site IPSec VPN - IEEE Xplore - ieee.org
- IPSec: Performance Analysis and Enhancements - WPI - wpi.edu
- A Clustering and Traffic-Redistribution Scheme for High-Performance IPsec VPNs - Springer
- Design, implementation and performance evaluation of IP-VPN - IEEE Xplore - ieee.org
- Performance comparison of IPsec and TLS based VPN technologies - IEEE Xplore - ieee.org

Search query:

```text
hybrid cloud connectivity systematic literature review IEEE 2023
```

Candidate sources:

- Systematic Literature Review of Cloud Computing Research Between 2010 and 2023 - ResearchGate
- Seamless energy-aware hybrid cloud - ScienceDirect
- Systematic Review of Integration Techniques in Hybrid Cloud Infrastructure Projects
- Hybrid Cloud Service Selection Strategies: A Qualitative Meta-Analysis - IEEE Xplore - ieee.org
- Distributed intelligence on the Edge-to-Cloud Continuum: A systematic literature review - arxiv.org
- Secure hybrid cloud computing: Approaches and use cases - IEEE Xplore - ieee.org
- Understanding challenges and architectural models of multi-cloud native applications - Springer Journal of Cloud Computing

Search query:

```text
Zero Trust architecture cloud peer reviewed survey IEEE Access 2022 2023
```

Candidate sources:

- Zero-trust architecture reinforced by artificial intelligence in cloud computing - ResearchGate
- Security of Zero Trust Networks in Cloud Computing: A Comparative Review - MDPI
- Prescriptive Zero Trust: Assessing the impact of zero trust on cyber attack prevention - arxiv.org
- A Systematic Literature Review on the Implementation and Challenges of Zero Trust Architecture Across Domains - PMC - nih.gov
- Zero Trust Architecture: A Systematic Literature Review - arxiv.org
- A Critical Analysis of Foundations, Challenges and Directions for Zero Trust Security in Cloud Environments - arxiv.org
- Zero Trust Architecture: A Comprehensive Survey - ResearchGate
- Zero-Trust Network Access - arxiv.org

Dissertation relevance:

- Provides academic grounding for performance reproducibility, BGP convergence, and VPN overhead.
- Useful for methodology decisions: repetitions, confidence intervals, controlled tests, and limits of simulation.
- Peer-reviewed sources should be prioritised over vendor blogs in the literature review.

## Methodology and Tooling

Added practitioner video reference from Willian on 2026-06-28:

- Hackone | CCIE Lucas Palma - "#61 - Como Decidir se Vale a Pena Cloud na área de TI?"
- Type: YouTube video / practitioner discussion.
- URL: https://youtu.be/8h4rQ6A-Qjs?is=pUyHk7tLhnKB0meB
- Accessed: 28 June 2026.
- Dissertation use: contextual practitioner source for cloud adoption decision-making and cost/benefit framing. Use as supporting context only; verify technical claims against primary AWS documentation, standards, or peer-reviewed sources before citing as evidence.

Search query:

```text
Linux tc netem network emulation packet loss latency methodology paper
```

Candidate sources:

- Can Realistic BitTorrent Experiments Be Performed on Clusters? - arxiv.org
- Simulate Network Latency and Packet Loss with tc netem on RHEL - oneuptime.com
- Network Latency and Packet Loss Emulation - calomel.org
- Using NetEm to Emulate Networks - SRT CookBook - github.io
- How to Simulate Network Latency with tc netem - oneuptime.com
- Emulating Network Latency And Packet Loss In Linux - openeye.blog
- Simulating latency and packet loss on a Linux host - Das Blinken Lichten
- Network Tools and Protocols lab: Emulating WAN with NETEM - sc.edu
- tc-netem(8) Linux manual page - man7.org

Search query:

```text
iperf3 throughput measurement methodology TCP UDP reproducible experiment
```

Candidate sources:

- How to Measure Network Throughput with iperf3 - oneuptime.com
- Gotham Testbed: a Reproducible IoT Testbed for Security Experiments and Dataset Generation - arxiv.org
- 60 GHz Multi-Gigabit Indoor WLANs: Dream or Reality? - arxiv.org
- The iperf3 Command: Measuring Network Throughput - speedtesthq.com
- ESnet iperf3 GitHub repository - github.com
- UHD-DPDK Performance Analysis for Advanced Software Radio Communications - arxiv.org
- How to Test UDP Throughput with iperf3 - oneuptime.com
- Troubleshooting Client Speed Using iPerf - Cisco Meraki Documentation
- Deterministic Scheduling over Wi-Fi 6 using Target Wake Time - arxiv.org

Search query:

```text
Terraform best practices module structure state management secrets
```

Candidate sources:

- 21 Terraform Best Practices to Improve your TF workflow - spacelift.io
- Terraform security: foundational practices - hashicorp.com
- Terraform Module Best Practices - Brainboard
- Terraform Best Practices: State, Security and Reuse - env0.com
- How to Follow Terraform Best Practices - oneuptime.com
- Terraform Security Best Practices: Secrets, State, and... - terraformpilot.com
- Managing secrets in Terraform: The Complete Guide - Cycode
- Terraform Modules Best Practices - americanchase.com
- Essential Best Practices for Effective Terraform Management - Medium

Dissertation relevance:

- iperf3 and netem sources support repeatable network testing methodology.
- Terraform sources support IaC implementation quality, state handling, and secret management.
- Prefer ESnet iperf3, Linux man pages, Red Hat documentation, and HashiCorp documentation as primary references where possible.

## ATU Dissertation and Structure

Search query:

```text
ATU Atlantic Technological University MSc dissertation thesis structure marking rubric
```

Candidate sources:

- Atlantic Technological University document AQAE005 - atu.ie
- About Our Theses - Theses & Dissertations - ATU Library LibGuides - libguides.com
- ATU Project Guidelines - Scribd
- Thesis and dissertation preparation guide references
- Atlantic Technological University Master's Programmes - mastersportal.com
- Rubrics for Dissertations - Alliant University Center for Teaching Excellence
- Formatting and Preparing Theses and Dissertations - Graduate School references

Dissertation relevance:

- Use official ATU sources first for structure, formatting, and assessment expectations.
- Non-ATU rubric sources can be useful only as general writing guidance.

## Follow-Up Actions

- Verify current AWS pricing and quotas directly from official AWS pages before final citation.
- Capture exact URLs and access dates for all official web sources.
- Download or bookmark key PDFs: NIST SP 800-77, NIST SP 800-207, RFC 4301, RFC 7296, AWS Hybrid Networking Lens.
- Build a formal bibliography file later, once the final citation style is confirmed.
- Separate source roles in the literature review: standards, vendor documentation, academic studies, and practitioner context.
