# Review runtime and evidence transport

Coordinator procedure for both modes. Read once. The [contract](review-contract.md) owns acceptance/verdicts; [recovery](recovery.md) is read only on failure, [Azure comparison](azure-description-check.md) only when identifiable remote inputs/tools exist. Keep those protocols out of primary prompts.

## Host and preparation

Run the coordinator at the top level; no nested dispatch or simulated personas. A delegated coordinator returns `needs_parent_dispatch`. Use the [Frontend Review Dispatcher Extension](batch-dispatch.md): inspect its environment tool once, freeze stage plans, and call its batch tool once per stage. The main agent must not dispatch individual subagents or manage transient retries. The Extension invokes Local `runSubagent` directly with the active Chat token, exact allowlisted `agentName`, complete `prompt` and `description`. Inspection workers use their agent-file model preferences without a tool model override; validators retain explicit intended model selection through the plan or setting. A missing Extension/worker/compatible tool or required validator model is a preflight blocker, not permission to fall back to main-agent mass dispatch. Other harnesses require [compatibility guidance](vscode-copilot-compatibility.md).

Resolve repository root before evidence-store setup. Batch independent pinned Git/context/Skill reads in one tool-call group or execution. Capture shared bytes once, then reuse immutable artifacts across complete seat packets. With the helper API, reuse one `EvidenceStore` instance across `capture_git` calls to avoid repeated interpreter/root setup. Acquire complete assigned hunks, relevant before/after files, package/config/callers and known necessary dependency source; expand for concrete questions rather than dump the whole repository. Required context must be ready for its seat.

Before dispatch, persist assignments and finite primary/validator/auxiliary caps. Every job has at most five total attempts, including its first invocation, with a 60-second wait after execution failure and a configurable 15-minute timeout per attempt. The Extension persists counters by run/job ID across correction stages; do not rename a failed job to reset its budget. Reserve one evidence repair, one split generation per original lineage and one corrected-draft cycle per validator pass under finite total caps. Auxiliary calls use the same five-attempt execution policy; optional final failure remains a disclosed skip. A lower user cap never silently lowers coverage.

## Capture and handoff

Create a run-scoped temporary store outside the resolved checkout and Git/common directories, checking symlinks. Only the coordinator and its deterministic Extension executor publish write-once source, packets, ledgers, attempts, raw/normalized outputs and drafts; append versions with predecessor references, never overwrite a shared ledger. Workers remain read-only. The Extension uses the evidence helper's SHA-256 object layout; its stage/job/attempt records are additional bookkeeping, not fabricated source receipts. Host immutable attachments are equivalent only with the same retention/access guarantees.

Use [review_evidence.py](../scripts/review_evidence.py) or equivalent byte-preserving transport:
```text
<python> <skill>/scripts/review_evidence.py capture-git --repo <repo> --store <store> -- <allowed-git-args>
<python> <skill>/scripts/review_evidence.py put --repo <repo> --store <store> --kind <kind> --source <file>
<python> <skill>/scripts/review_evidence.py verify --repo <repo> --store <store>
```
Each capture retains raw stdout/stderr/exit status and origin. Snapshot hashes use captured bytes with explicit lengths/separators, never normalized display text. A persisted failed command is not valid source evidence. Disable external diff/textconv, worktree clean/process filters and lazy fetch; restrict comparisons to frozen index/base or pinned commit/tree IDs. Missing objects stay unavailable. Status is advisory and may be omitted with a reason.

For each invocation:
1. Persist its self-contained packet/assignment before calling.
2. The Extension persists the exact returned final text before parsing, including failed/retired attempts; UTF-8 text is not provider wire bytes or an internal transcript. No result means an error record. Tool exceptions and error text inside fulfilled results are both execution failures.
3. Verify stored SHA-256/length and origin. Normalize once, persist separately with `raw_ref` and transformation log, then accept or classify failure.
4. Before handoff, verify required artifacts and supply actual readable bytes/attachments, receipts and provenance. A hash/ID/summary alone is insufficient. Retransmit existing verified content rather than rerun successful reviews.
5. Require actual `inspected_raw_ids`/`inspected_evidence_ids` and compare them with required artifact IDs before accepting validator decisions.

Packets bind protocol v3, packet/snapshot/scope, mode Git identities, seat/batch IDs, exact criteria, assigned cells and a source manifest. Each evidence entry has origin/path/side/lines/hash and actual text or an accessible immutable artifact. Newly discovered excerpts must be captured/reacquired and origin/hash-verified by the coordinator; worker-computed hashes are not verification. Claim bundles bind finding fields, original `(raw_id, finding_id)` mappings, disposition and evidence hashes in `bundle_id`. Keep counters/attempt metadata in coordinator records rather than every finding.

## Normalize and precheck once

Prefer compact JSON; it is not a host-enforced format. Permit only BOM/whitespace removal or extraction of one complete unambiguous fenced JSON object. Preserve exact raw text and log transformations. Never repair braces, fill absent fields, convert prose into completion, change identities or discard substantive surrounding text. Duplicate keys, ambiguous objects and actual truncation require recovery; absent optional counts/markers alone do not.

Use [review_preflight.py](../scripts/review_preflight.py) with [its input adapter](preflight-input.md) for deterministic JSON/identity/scope checks and per-cell seat counts; verify evidence bytes with the existing evidence helper. Run on the selected final attempts for a ready group, then reuse the immutable report until inputs change. Its report is mechanical evidence, not a finding decision, independence proof or substitute for raw-output inspection. Equivalent host checks are allowed when Python is unavailable.

## Parallel reviewers and stage aggregation

Prepare initial primary packets, including both angles for every selected Skill/scope, and submit one primary stage plan. The Extension launches all jobs by default (`maxConcurrency=0`); a positive configured cap applies across stages in the same Extension host. It does not bypass provider limits. Failed calls wait 60 seconds before retry; waiting jobs release execution slots. Default timeout is 15 minutes from attempt launch, excluding queue/retry delay. Timeout requests cancellation and observes settlement before retry; an unacknowledged call interrupts the stage and blocks further dispatch instead of duplicating it. User cancellation stops queued work and retries. Editor/Extension crashes are interruptions, not promised resumable background execution.

The Extension writes each result immediately, but returns to the main agent only after every stage job returns, exhausts five attempts, or reaches an explicit interrupted/cancelled outcome. Its response contains only stage identity/state and an external manifest descriptor, never the combined worker outputs. Read the manifest and all referenced per-job outcomes/raw/normalized artifacts in bounded chunks; a path/hash is a retrieval handle, not inspected evidence. `returned` means a well-formed response, not valid coverage, validator approval or absence of findings. Blocked/degraded reviewers and negative validator decisions return for semantic repair without blind transient retries. All failed jobs stay in the manifest.

After the primary barrier, accept eligible seats once and maintain a cell-to-seat map and stable root-cause candidate table with original IDs/raw refs, severity/evidence and drop/dispute dispositions. Map every accepted raw finding to one candidate/disposition row, including reasoned unsupported drops; deduplication preserves all original pairs and evidence. Keep reviewers blind. Avoid formatter/consensus calls and repeated prose-report drafts. Acquire optional Azure inputs during preparation and add its worker to the primary plan when ready; otherwise use a separate auxiliary/repair stage and settle it before the final manifest.

## Validator batches

Use [packet assembly](../templates/validator-prompt.md): common envelope plus only one selected batch prompt.
- **Coverage:** after the primary stage settles, prepare batches auditing assignments, accepted raw/normalized content, criteria, integrity and quorum. Return a `raw_finding_inventory` with one `{raw_id, finding_ids}` row per accepted raw artifact, including empty lists for clean results. Inventory comes from inspected raw bytes. Terminal failures close with explicit gaps after bounded recovery, never an indefinite wait for an accepted seat.
- **Claims:** once primary outcomes and deduplicated candidate dispositions are stable, include independent retained/credible dropped/disputed claim batches alongside coverage batches in one validation-stage plan. Target about three claims and 2,000 output tokens per call, adjusted to actual limits; these are sizing targets, not bug/evidence caps. No claim-requiring candidates means no claim calls; raw-finding reconciliation still applies. Read outcomes only after the validation-stage barrier.
- **Final manifest:** wait until required children, corrections and auxiliary status settle. Reconcile coverage-audited raw inventories with every candidate/disposition, then reconcile claim decisions with the published findings and child IDs/hashes. Confirmed claims cannot remain dropped or disappear through an unverified merge; no successful sibling hides a failed/missing child.

Each result must match its own packet/snapshot/scope/pass/batch/draft identities, partition `required_ids` into checked/unresolved, account for required inspected artifacts and contain no foreign/duplicate decisions. Check each coverage inventory's raw IDs against its required accepted raw artifacts; union by `(raw_id, finding_id)`, never by bare finding ID or counts. Claims echo exact bundle IDs. Partial batches do not adjudicate pending work outside their scope; final aggregation checks the whole run.

Preserve original child input identities. Reuse coverage decisions only for unchanged assignments, accepted raw/normalized records, criteria and required IDs; reuse claim decisions only for exact unchanged bundles. Changed evidence/dispositions invalidate affected decisions in every pass. Apply [bounded recovery/correction](recovery.md) without resetting counters; final manifests are checked again after correction.

Render the Chinese report once from the validated manifest. Staged mode still rechecks HEAD/index before publication; branch mode keeps its pinned commits. Substantive report changes return through correction. Keep artifacts until validation/reporting finish.
