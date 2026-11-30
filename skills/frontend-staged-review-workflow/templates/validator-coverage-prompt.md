# Coverage batch body

Populate only for coverage:
```text
Inputs: {ASSIGNMENTS_AND_LEDGER_SLICE}, {COMPLETE_RAW_ACCEPTED_OUTPUTS},
{NORMALIZED_RECORDS_AND_TRANSFORMATIONS}, {CRITERIA_AND_PINNED_SCOPE},
{OPTIONAL_MECHANICAL_PREFLIGHT_REPORT}.

Compare each accepted record with its actual raw response. Only lossless
presentation normalization is allowed. Verify identities, actual criteria,
explicit completed status, full assigned scope and independent-seat quorum for
every required cell. Count each reviewer seat once; validators/consensus add no seats.
Inspect all assigned artifacts; a preflight report does not replace them.

Return raw_finding_inventory=[{raw_id, finding_ids}], with exactly one row for
every required accepted raw artifact, listing every finding ID actually present
(including [] for a clean result). Compare against the full raw findings array,
not a coordinator summary or count; never erase a finding during normalization.
Use (raw_id, finding_id) as the original identity. Missing/unreadable inventory
is an error, never an inferred empty list. This audit does not wait for candidate
deduplication; the final manifest checks the resulting mapping.

Report affected IDs, concrete gaps and corrected per-cell totals. Do not validate
claim truth or a global verdict in this batch. Terminal failures remain explicit
coverage gaps; missing optional markers alone are not failures.
finding_checks=[]; verdict_supported=false.
```
