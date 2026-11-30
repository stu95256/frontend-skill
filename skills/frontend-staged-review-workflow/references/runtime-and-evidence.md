# Review runtime and evidence transport

Coordinator procedure for both modes. Read once. The [contract](review-contract.md) owns acceptance/verdicts; [recovery](recovery.md) is read only on failure, [Azure comparison](azure-description-check.md) only when identifiable remote inputs/tools exist. Keep those protocols out of primary prompts.

## Host and preparation

Run the coordinator at the top level; no nested dispatch or simulated personas. A delegated coordinator returns `needs_parent_dispatch`. Use the [stage input/result contract](batch-dispatch.md) for required capabilities, model inputs and submission. Other harnesses require [compatibility guidance](vscode-copilot-compatibility.md#review-tool-boundary).

Resolve repository root before evidence-store setup. Batch independent pinned Git/context/Skill reads. Capture shared bytes once, then reuse immutable artifacts across complete seat packets. Acquire complete assigned hunks, relevant before/after files, package/config/callers and known necessary dependency source; expand for concrete questions rather than dump the whole repository. Required context must be ready for its seat.

Before dispatch, persist assignments and semantic-repair budgets. Reserve one evidence repair, one split generation per original lineage and one corrected-draft cycle per validator pass under finite total caps. These budgets govern changed review inputs and adjudication. A lower user cap never silently lowers coverage.

## Capture and handoff

Create a run-scoped temporary store outside the reviewed checkout and Git/common directories. Persist frozen source, packets, ledgers and drafts there; append versions with predecessor references. Keep returned artifacts unchanged. Workers remain read-only.

Use [review_evidence.py](../scripts/review_evidence.py) or equivalent byte-preserving transport:
```text
<python> <skill>/scripts/review_evidence.py capture-git --repo <repo> --store <store> -- <allowed-git-args>
<python> <skill>/scripts/review_evidence.py put --repo <repo> --store <store> --kind <kind> --source <file>
<python> <skill>/scripts/review_evidence.py verify --repo <repo> --store <store>
```
Each capture retains raw stdout/stderr/exit status and origin. Snapshot hashes use captured bytes with explicit lengths/separators, never normalized display text. A persisted failed command is not valid source evidence. Disable external diff/textconv, worktree clean/process filters and lazy fetch; restrict comparisons to frozen index/base or pinned commit/tree IDs. Missing objects stay unavailable. Status is advisory and may be omitted with a reason.

Before handoff, verify required artifacts and supply readable bytes/attachments, receipts and provenance. A hash/ID/summary alone is insufficient. Reuse existing verified evidence. Compare returned `inspected_raw_ids`/`inspected_evidence_ids` with required artifact IDs before accepting validator decisions.

Packets bind protocol v3, packet/snapshot/scope, mode Git identities, seat/batch IDs, exact criteria, assigned cells and a source manifest. Each evidence entry has origin/path/side/lines/hash and actual text or an accessible immutable artifact. Newly discovered excerpts must be captured/reacquired and origin/hash-verified by the coordinator; worker-computed hashes are not verification. Claim bundles bind finding fields, original `(raw_id, finding_id)` mappings, disposition and evidence hashes in `bundle_id`. Keep semantic-repair history in coordinator records rather than every finding.

## Validate returned evidence

Prefer compact JSON; it is not a host-enforced format. Check that returned normalized records faithfully represent their raw output and inspect the recorded transformations. Never repair malformed returned records, fill absent fields, change identities or rewrite returned artifacts. Missing or invalid required evidence remains a gap; absent optional counts/markers alone do not.

Use [review_preflight.py](../scripts/review_preflight.py) with [its input adapter](preflight-input.md) for deterministic JSON/identity/scope checks and per-cell seat counts; verify evidence bytes with the existing evidence helper. Run on the selected returned results for a ready group, then reuse the immutable report until inputs change. Its report is mechanical evidence, not a finding decision, independence proof or substitute for raw-output inspection. Equivalent host checks are allowed when Python is unavailable.

## Parallel reviewers and stage aggregation

Prepare initial primary packets, including both angles for every selected Skill/scope, and submit one primary stage plan. Wait for its returned manifest before aggregating results.

Read outcomes under the [stage result contract](batch-dispatch.md#read-the-result). Inspect blocked/degraded reviews and negative validator decisions for semantic repair.

After the primary barrier, accept eligible seats once and maintain a cell-to-seat map and stable root-cause candidate table with original IDs/raw refs, severity/evidence and drop/dispute dispositions. Map every accepted raw finding to one candidate/disposition row, including reasoned unsupported drops; deduplication preserves all original pairs and evidence. Keep reviewers blind. Avoid formatter/consensus calls and repeated prose-report drafts. Acquire optional Azure inputs during preparation and add its worker to the primary plan when ready; otherwise use a separate auxiliary/repair stage and settle it before the final manifest.

## Validator batches

Use [packet assembly](../templates/validator-prompt.md): common envelope plus only one selected batch prompt.
- **Coverage:** after the primary stage settles, prepare batches auditing assignments, accepted raw/normalized content, criteria, integrity and quorum. Return a `raw_finding_inventory` with one `{raw_id, finding_ids}` row per accepted raw artifact, including empty lists for clean results. Inventory comes from inspected raw bytes. Terminal failures close with explicit gaps after bounded recovery, never an indefinite wait for an accepted seat.
- **Claims:** once primary outcomes and deduplicated candidate dispositions are stable, include independent retained/credible dropped/disputed claim batches alongside coverage batches in one validation-stage plan. Target about three claims and 2,000 output tokens per call, adjusted to actual limits; these are sizing targets, not bug/evidence caps. No claim-requiring candidates means no claim calls; raw-finding reconciliation still applies. Read outcomes only after the validation-stage barrier.
- **Final manifest:** wait until required children, corrections and auxiliary status settle. Reconcile coverage-audited raw inventories with every candidate/disposition, then reconcile claim decisions with the published findings and child IDs/hashes. Confirmed claims cannot remain dropped or disappear through an unverified merge; no successful sibling hides a failed/missing child.

Each result must match its own packet/snapshot/scope/pass/batch/draft identities, partition `required_ids` into checked/unresolved, account for required inspected artifacts and contain no foreign/duplicate decisions. Check each coverage inventory's raw IDs against its required accepted raw artifacts; union by `(raw_id, finding_id)`, never by bare finding ID or counts. Claims echo exact bundle IDs. Partial batches do not adjudicate pending work outside their scope; final aggregation checks the whole run.

Preserve original child input identities. Reuse coverage decisions only for unchanged assignments, accepted raw/normalized records, criteria and required IDs; reuse claim decisions only for exact unchanged bundles. Changed evidence/dispositions invalidate affected decisions in every pass. Apply [bounded recovery/correction](recovery.md) within the declared semantic-repair budgets; final manifests are checked again after correction.

Render the Chinese report once from the validated manifest. Staged mode still rechecks HEAD/index before publication; branch mode keeps its pinned commits. Substantive report changes return through correction. Keep artifacts until validation/reporting finish.
