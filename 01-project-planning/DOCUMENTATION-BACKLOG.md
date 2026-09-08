# Documentation and Repository Review Backlog

**Status:** Open work register after Commit 4.
**Baseline:** `b272693214305f69499b40a6d6ae5542007e6e8e`.

The earlier documentation commit completed a defined subset of the review;
it did not certify every README, sprint, note or folder as complete. A
`PRESENT` result from a file inventory means only that the file exists.
This register separates confirmed deficiencies from items still requiring
inspection.

| Order | Area | Current finding | Required completion | Gate |
|---|---|---|---|---|
| 1 | Python analysis README | Reviewed version omits `test_publication_integrity.py` and does not explain the current quality gate | Update pipeline, commands, sources and limitations | Documentation agrees with the current code |
| 2 | Dataset contract | Six processed datasets exist, but a unified data dictionary and provenance contract are still needed | Establish this contract and implement validation | Source-to-result traceability |
| 3 | Sprint 1–17 chronology | The sprint index is populated, but historical notes and READMEs are not all independently reconciled | Review original evidence and completion records in chronological order | No invented or reassigned sprint work |
| 4 | Sprint 16 | No direct S16-labelled evidence is established in the tracked index | Inspect the actual planning/notes before assigning any work | Gap remains explicit until evidence supports a change |
| 5 | Results documentation | Dataset and results indices exist | Check sample counts, units, source links, exclusion rules and table/chart correspondence | Exact analytical provenance |
| 6 | Monitoring | Existing evidence is retained; reusable Terraform module remains reserved | Reconcile deployed/manual resources and write runbooks before extending IaC | No duplicate or falsely claimed resources |
| 7 | Terraform / Ansible / PowerShell | Code and READMEs require a separate implementation review | Verify prerequisites, safe defaults, error handling and actual commands | Reproducible documented workflows |
| 8 | References | Bibliography requires source-by-source verification | Confirm publication details, DOI/URL, relevance and citation support | No unsupported research claims |
| 9 | Folder cleanup | Empty and generated directories exist, including private local material | Classify tracked/untracked content before proposing moves or removals | No historical evidence or user work lost |
| 10 | Final figures and Word | User has deferred final production | Reconcile with the final manuscript and verified datasets | Readable figures and correct captions |

## Review sequence

Complete the dataset contract and implementation tests first, then correct
the relevant README and evidence index in the same bounded change set.
Continue with sprint chronology, monitoring and runbooks, infrastructure
documentation, repository cleanup and references. The Word, final diagrams,
video and presentation remain deferred.

Do not mark a folder complete merely because a README exists. A useful
README explains purpose, actual contents, inputs, outputs, prerequisites,
how to run or validate, limitations, and where evidence is retained.
Reserved or intentionally empty folders should say why they exist rather
than contain fabricated implementation details.

## Preservation rules

Keep original sprint evidence and historical completion notes in their
existing locations. Do not delete `.local-secrets`, raw captures, plan/state
files or generated work as a cosmetic cleanup. Do not stage the current Word
draft, `S13-007-statistical-analysis-summary.txt`, or the untracked Draw.io
work as part of a dataset/documentation commit.

No file or folder removal is authorised by this backlog. Any cleanup will
begin with a separate inventory and explicit approval.
