# Documentation and Repository Review Backlog

**Status:** Open work register, updated after Commit 9.
**Reviewed baseline:** `4bd0f0f19a272011e5c7348bddbd1f06741565d4`.

The earlier documentation work completed a defined subset of the review; it
did not certify every README, sprint, note or folder as complete. A `PRESENT`
result from an inventory means only that a file exists. This register
separates verified implementation work from documentation still requiring
inspection. It does not authorise deletion or replacement of user work.

## Verified checkpoints

| Area | Current status | Evidence / remaining qualification |
|---|---|---|
| Dataset validation | Implemented and tested | `validate_dataset.py`; source inventory, schemas, historical counts and UDP SHA256 manifest. The older data-contract prose still needs a current-status reconciliation. |
| Independent statistics | Implemented and tested | `audit_statistics.py`, `STATISTICAL-REVIEW.md`; 35 summary rows and 340 fields. Descriptive analysis only. |
| Evidence checkout portability | Fixed and tested | Commit `2ce492ebdd09f619b158bf4c27503813cfac965e`; `.gitattributes` and five regression cases protect the 30 published UDP JSONs. |
| Isolated evidence-to-results rebuild | Implemented and tested | Commit `4bd0f0f19a272011e5c7348bddbd1f06741565d4`; 80 records / 549 fields, six tables / 340 fields, eight required PNGs. Original results were not replaced. |
| Quality gate | Passed at reviewed baseline | GitHub Actions run #14: 118 Python tests passed on Linux; four jobs succeeded. Windows: 117 passed, one symlink skip. |
| Pipeline README | Review update prepared | Reconcile commands, structure, source locations and limitations with the current code; verify before committing this documentation change. |

The earlier `07-testing/REBUILD-VERIFICATION.md` remains a historical review
record. Its initial ZIP-copy failure has since been traced to Git's Windows
line-ending conversion and addressed by the committed attribute rule. Do not
rewrite the historical measurement or manifest to make a copied file pass.

## Remaining review sequence

| Order | Area | Current finding | Required completion | Gate |
|---|---|---|---|---|
| 1 | Dataset and results documentation | Validation and rebuild are implemented; some earlier prose still describes them as pending | Reconcile `DATASET-CONTRACT.md`, `RESULTS-INDEX.md` and the historical rebuild record with current implementation and source links | Documentation agrees with the code and verified evidence |
| 2 | Sprint 1–17 chronology | Index populated, but historical notes and READMEs are not all independently reconciled | Review original evidence and completion records in chronological order | No invented or reassigned sprint work |
| 3 | Sprint 16 | No direct S16-labelled evidence established in the tracked index | Inspect actual planning and notes before assigning work | Gap remains explicit until evidence supports a change |
| 4 | Monitoring | Existing evidence retained; reusable Terraform module remains reserved | Reconcile deployed/manual resources and write runbooks before extending IaC | No duplicate or falsely claimed resources |
| 5 | Terraform / Ansible / PowerShell | Code and READMEs require separate implementation review | Verify prerequisites, safe defaults, error handling and actual commands | Reproducible documented workflows |
| 6 | References | Bibliography requires source-by-source verification | Confirm publication details, DOI/URL, relevance and citation support | No unsupported research claims |
| 7 | Folder cleanup | Empty and generated directories exist, including private local material | Classify tracked/untracked content before proposing moves or removals | No historical evidence or user work lost |
| 8 | Final figures and Word | User has deferred final production | Reconcile with final manuscript and verified datasets | Readable figures and correct captions |

## Review sequence and preservation

Finish the remaining technical and evidence-documentation checks before
final Word, diagrams, video or presentation work. A useful README explains
purpose, actual contents, inputs, outputs, prerequisites, how to run or
validate, limitations and retained evidence. Reserved folders should say why
they exist rather than contain fabricated implementation details.

Keep original sprint evidence and historical completion notes in their
existing locations. Do not delete `.local-secrets`, raw captures, plan/state
files or generated work as cosmetic cleanup. Do not stage the current Word
draft, `S13-007-statistical-analysis-summary.txt`, locally modified SVGs or
untracked Draw.io work as part of a documentation commit.

No file or folder removal is authorised by this backlog. Any cleanup begins
with a separate inventory and explicit approval. No new AWS experiment or
deployment is implied by documentation completion.
