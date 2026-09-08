# Technical Completion Roadmap

**Goal:** Complete a defensible Level 9 applied research artefact and a
professional cloud-engineering portfolio before final manuscript formatting.

**Baseline:** `ea4e00dfe180170fcc255936a495f6b32e870396`.
This roadmap is a plan, not a claim that future gates have passed.

## Working rules

- One bounded change set and one checkpoint at a time.
- Preserve committed history, raw evidence, the current Word draft and
  separately modified `S13-007-statistical-analysis-summary.txt`.
- Do not use `git add .` for mixed documentation/evidence work.
- No deletion or repository history rewrite without an inspected inventory
  and explicit approval.
- No Terraform apply/destroy or other AWS changes without a fresh plan and
  explicit approval.
- Do not publish private evidence, credentials, state, plan files or live
  endpoint information. Current-tree sanitisation does not erase Git history.
- Record command, tool version, input, output, expected result and actual
  result for every new technical validation.
- Keep measured values, assumptions, estimates and future work separate.

## Commit 4 - Architecture decisions and research traceability

**Scope:** Update `03-architecture/designs/design-decisions.md`; add
`03-architecture/IMPLEMENTATION-TRACEABILITY.md` and this roadmap.

**Gate:** Exact three-file scope, source links verified, no unsupported
implementation claims, protected working files unchanged, diff check clean.

**Deferred:** Final Draw.io production, PNG/SVG exports and Word edits.

## Next - Dataset and statistical analysis hardening

Create a canonical data contract over the existing processed datasets before
creating another data directory. The existing `07-testing/results/processed/`
and `07-testing/results/tables/` remain the starting point.

The dataset contract should define source evidence, run identifier, tunnel,
test type, offered rate, duration, unit, timestamp/timezone, software version,
measurement direction, raw-file hash, validity flag and exclusion reason.
Fields unavailable in historical evidence must remain missing rather than
being invented. Keep raw, processed and aggregate data distinct.

Add a reproducible dataset builder and validation tests only after the source
schema is reviewed. Validate duplicate IDs, missing values, units, sample
counts, group completeness, numeric ranges and provenance. Preserve all
30 UDP observations and their manifest integrity. Reconcile latency, TCP,
recovery and cost sample counts against the actual sources.

Rebuild descriptive statistics and charts in a clean environment. Report
sample count, central tendency, variability and appropriate uncertainty.
A confidence interval, hypothesis test or causal claim requires a justified
method and assumptions; do not manufacture significance. Verify cost units,
tax treatment and time period separately.

**Gate:** Source-to-result traceability, deterministic rebuild, numerical
regression tests, no unexplained missing or excluded observations.

## Next - Code, scripts and quality-gate hardening

Review Python, PowerShell, Terraform and Ansible as separate change sets.
Improve input validation, error handling, dependency pinning, test isolation,
documentation and safe defaults. Ensure validation scripts fail with a
nonzero exit code and never print PASSED after an earlier failure.

Extend CI with dataset integrity and regenerated-output comparisons where
appropriate. Keep the existing Python, Terraform, Ansible and repository
security checks. Pin tool/action versions deliberately after compatibility
review. CI must not deploy AWS infrastructure.

**Gate:** Full relevant test suite passes locally and in GitHub Actions;
the analysis rebuild is reproducible; no protected file is staged.

## Next - Monitoring and infrastructure reproducibility

Inventory the existing AWS monitoring resources before adding Terraform
definitions. Reconcile CloudWatch metrics, logs, alarms and Flow Logs with
the retained evidence. Document collection frequency, timing limitations,
retention and operational runbooks.

Review mutable AMI selection, Terraform inputs, provider versions and
planned changes. Any live resource change requires a reviewed plan.
Distinguish monitoring implemented manually from resources managed by IaC.

**Gate:** Accurate inventory and runbooks; no duplicate resource creation;
no unintended replacement; validated monitoring claims.

## Next - Repository navigation, evidence and cleanup

Review the root README, reproducibility guide, evidence index and all
relevant folder READMEs. Make prerequisites, build, validation, data analysis,
limitations and examiner navigation discoverable. Keep historical sprint
evidence in its original location and cross-reference it rather than
renaming evidence to fit a narrative.

Inventory tracked and untracked files before cleanup. Classify each as
source, evidence, generated output, private local material, obsolete
duplicate or unresolved. Populate a folder only when it has a real purpose.
Preserve intentional placeholders and do not create empty directories merely
to make the tree look complete.

**Gate:** Every proposed removal reviewed; no historical evidence lost;
no duplicate canonical datasets; no sensitive material staged.

## Next - Research and reference quality

Reconcile the exact research questions with the test matrix, results and
conclusions. Verify each academic reference against its publisher or
authoritative record, including DOI, authors, year and relevance. Separate
peer-reviewed research, standards, vendor documentation and student examples.
Remove unsupported claims and irrelevant references from the current
manuscript/reference set without rewriting repository history.

**Gate:** Every substantive research claim has appropriate support and
every reported measurement has a traceable source.

## Final - Dissertation, figures and presentation

Only after technical and evidence gates: update the existing Word document,
complete implementation and results/analysis/conclusions, reconcile the final
table of contents and figure numbering, and produce the final large-format
Draw.io figures from the verified data.

Use readable fonts and split dense figures when necessary. Do not place Word
page numbers inside diagrams. Export PNG/SVG, verify captions and cross-
references, prepare the presentation and 10-minute video, then perform the
final academic and publication review.

**Gate:** Final manuscript agrees with the committed evidence; all figures
are legible; references and appendices resolve; no template text remains.

## Professional portfolio outcome

The final repository should demonstrate the engineering practices behind the
research: controlled changes, evidence-backed troubleshooting, reproducible
analysis, secure publication, meaningful CI, infrastructure review and
operational documentation. It supports applications for cloud/infrastructure
engineering roles without claiming production certification or guaranteeing
a promotion.
