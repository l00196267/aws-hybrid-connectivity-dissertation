# Dissertation Working Material

This directory contains dissertation writing material and figures derived from the implemented AWS hybrid connectivity laboratory.

The Site-to-Site VPN was implemented and evaluated across connectivity, performance, reliability, security, monitoring, reproducibility and cost.

## Dissertation Evidence Flow

```text
Research questions
        |
Experimental methodology
        |
Retained operational evidence
        |
Processed datasets
        |
Statistical tables and figures
        |
Results and analysis
        |
Conclusions and limitations
```

## Main Repository Sources

- Research questions: `../01-project-planning/supervisor-meetings/Research_Questions.md`
- Architecture: `../03-architecture/`
- Experimental methodology: `../07-testing/`
- Retained evidence: `../10-evidence/`
- Results index: `../07-testing/RESULTS-INDEX.md`
- Sprint chronology: `../10-evidence/SPRINT-INDEX.md`

## Writing Principle

Operational events are separated from controlled experiments. Troubleshooting performed while restoring the VPN environment is useful implementation evidence, but it is not automatically presented as a controlled reliability experiment.

## Figures

Dissertation figures are maintained under `figures/` and in generated testing outputs where appropriate. Architecture source diagrams remain under `../03-architecture/diagrams/`.
