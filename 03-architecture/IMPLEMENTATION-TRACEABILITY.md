# Implementation and Research Traceability

**Purpose:** Provide an examiner-facing map from the research questions to
the implementation, evidence and remaining verification work.

**Reviewed revision:** `ea4e00dfe180170fcc255936a495f6b32e870396`.
This is a source-based snapshot, not a live AWS inventory. The final
dissertation should cite the exact committed revision used for each result.

## Research-question coverage

| Question | Implementation or method | Retained evidence / result | Remaining verification |
|---|---|---|---|
| RQ1 - Performance | Private VPN path; ICMP, TCP and UDP tests | `10-evidence/performance/sprint-10/`; `10-evidence/performance/sprint-17/udp-jitter/`; `07-testing/results/tables/` | Reconcile sample counts, units, run definitions and uncertainty with the final results narrative. |
| RQ2 - Reliability | Two tunnels; controlled disruptions; source-aware routing | `10-evidence/connectivity/sprint-07/`; `10-evidence/monitoring/sprint-08/`; `10-evidence/reliability/sprint-17/`; `07-testing/results/tables/recovery-summary.csv` | Separate controlled trials from environmental repair; confirm timing definitions and the number of valid trials. |
| RQ3 - Security | IPsec, private EC2, security groups and traffic/monitoring validation | `10-evidence/security/sprint-09/`; `05-terraform/modules/vpc/main.tf`; `05-terraform/modules/ec2/main.tf` | Confirm negotiated crypto against retained logs; record permissive egress and selected Zero Trust scope. |
| RQ4 - Trade-offs | Observed AWS costs; deployment and operating decisions | `10-evidence/operations/sprint-11/`; `07-testing/results/tables/cost-service-summary.csv`; `07-testing/results/tables/vpc-cost-summary.csv` | Reconcile billing period, tax, units and any theoretical comparator; do not present a projection as measured spend. |
| RQ5 - Reproducibility | Terraform, analysis code, evidence integrity and CI | `05-terraform/`; `06-automation/`; `.github/workflows/dissertation-quality-gate.yml`; `10-evidence/SPRINT-INDEX.md` | Demonstrate a clean independent analysis rebuild; document prerequisites and distinguish syntax checks from deployment validation. |

The complete wording of RQ1-RQ5 remains in
`01-project-planning/supervisor-meetings/Research_Questions.md`.

## Implementation truth table

| Component | Reviewed source | Status and interpretation |
|---|---|---|
| VPC, public/private subnets and Internet Gateway | `05-terraform/modules/vpc/main.tf` | Defined in Terraform; historical deployment evidence is in Sprint 4. |
| S3 Gateway endpoint | `05-terraform/modules/vpc/main.tf` | Defined for the private route table; not a general Internet or NAT substitute. |
| NAT Gateway | Reviewed VPC module | Not defined in the reviewed module. Do not describe it as implemented. |
| Private EC2 | `05-terraform/modules/ec2/main.tf` | Public IP disabled, encrypted root and IMDSv2 required. AMI selection remains mutable. |
| Site-to-Site VPN | `05-terraform/modules/vpn/main.tf` | VGW, Customer Gateway, connection and static routes. |
| IPsec profile | Retained operational evidence | IKEv1 observed; exact negotiated suite requires evidence review. |
| Monitoring | `05-terraform/modules/monitoring/README.md`; Sprint 8 evidence | Monitoring exists in the experiment; reusable Terraform module is reserved. |
| Python analysis | `06-automation/python/` | 36-test suite at the reviewed baseline; CI verifies six tables and eight charts. |

## Evidence status rules

- **Implemented** means supported by configuration and/or retained deployment evidence.
- **Measured** means a defined test produced retained observations.
- **Validated** means a specified check passed; it does not imply every quality property.
- **Planned** means future work and must not be written as a completed result.
- **Unresolved** means the source or interpretation needs further verification.

## Corrections carried forward

The historical Sprint 15 test count is not the current test count. Monitoring
is not wholly Terraform-managed. Static routing must not be described as BGP.
IKEv2 must not replace the observed IKEv1 result. The current VPC module has an
S3 Gateway endpoint and no NAT Gateway. A tunnel showing UP is not proof of
end-to-end reachability.

The final dataset and manuscript will distinguish planned test procedures,
observed execution, descriptive statistics, limitations and future work.
Historical evidence and existing figures are not modified by this document.
