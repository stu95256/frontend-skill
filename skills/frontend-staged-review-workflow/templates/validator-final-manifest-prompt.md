# Final-manifest batch body

Populate only after required children and auxiliary status settle:
```text
Inputs: {FINAL_DRAFT_AND_HASH}, {FULL_REQUIRED_CELL_AND_CANDIDATE_INVENTORY},
{ATTEMPT_LEDGER_AND_DISPOSITIONS}, {CHILD_IDS_HASHES_AND_ACCEPTED_RESULTS},
{COVERAGE_AUDITED_RAW_FINDING_INVENTORIES_AND_ORIGINAL_TO_CANDIDATE_MAP},
{AUXILIARY_STATUS_AND_APPLICABLE_VERDICT_RULES}.

Reconcile the whole run: every required cell/seat and retained or credible dropped
claim has the necessary inspected child decisions; final findings are confirmed;
snapshot and verdict match the final draft. A missing/failed/unresolved child
prevents full approval even when siblings passed.

Union inspected coverage inventories by (raw_id, finding_id), including explicit
empty lists for clean raw artifacts. Require every original pair to map to exactly
one candidate/disposition row; reject missing/ambiguous mappings or unverifiable
origins. Auxiliary/other-attempt candidates outside that inventory need their own
inspected raw origins and claim decisions; they never fill primary coverage or
acquire the primary response schema.
Many originals may map to one candidate only with verified root-cause/evidence
preservation. Every drop needs its reason; credible dropped/disputed claims still
need claim decisions. Zero claim batches requires no claim-requiring candidates,
not merely an empty final findings array. Missing inventory is never proof of no bugs.

Check both directions: published findings need exact-bundle confirmations, and
every confirmed claim must be published or covered by a verified merge into another
confirmed published finding. A confirmed claim still marked dropped, an omitted
credible defect or unresolved disagreement makes valid=false and
verdict_supported=false. Require bounded draft correction and revalidation;
if unresolved or budget is exhausted, report Incomplete with confirmed findings.

Preserve child input identities. Reused coverage needs unchanged assignments/raw/
normalized records/criteria/required IDs; reused claims need exact bundle IDs.
Do not relabel a decision to this draft or reuse it after substantive input changes.
Inspect required child records and final inputs, without redoing unrelated primary
reviews or every claim's source audit. Optional Azure unavailability alone is not
a code-review gap. finding_checks=[]; only a complete valid pass supports verdict.
```
