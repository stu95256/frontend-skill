# File-backed Extension dispatch

Both review modes require Frontend Review Dispatcher in VS Code Local. Build its VSIX from the catalog's `extensions/frontend-review-dispatcher` source and install it with `code --install-extension <absolute-vsix-path>` into the Extension host that owns the workspace (the remote host for Remote SSH/WSL). Enable its tools and retain the existing installed named workers. No native Copilot adaptation or provider credential setup is performed by this Extension.

## Prepare once

Call `frontend-skill.frontend-review-dispatcher/environment` (`frontendReview_environment`) to inspect the actual Local subagent schema, configured settings and available model names. Check named-worker discovery and model preferences in Chat Diagnostics. Inspection workers use their installed agent files' `model` configuration: the Extension omits the tool model argument for Frontend Reviewer and Frontend Security Reviewer, including retries/repairs/auxiliary jobs. Do not duplicate reviewer model names in skills or plans. Validator jobs retain explicit model selection: use the intended exact `Model Name (vendor)` in `plan.model` or `frontendReviewDispatcher.model`; an absent/unknown validator model blocks dispatch. These values never override inspection workers. The public API exposes neither the Chat picker model nor the resolved worker model. Verify reviewer preferences are available because the host can fall back when none resolves. Ask only if a required validator selection cannot be determined from the current request/configuration.

The coordinator captures source/criteria and assembles complete prompts as usual. Create its evidence store outside the resolved checkout and Git/common directories, and put each UTF-8 prompt plus the stage plan inside that store. Compute the prompt SHA-256 over the exact saved bytes. Never pass reviewer content as a filesystem path without its actual readable frozen evidence.

## Stage plan

Create one JSON plan with this shape (replace sample paths/identities and the example SHA with actual values):

```json
{
  "schema": "frontend-review-stage-v1",
  "repoPath": "/work/project",
  "storePath": "/tmp/frontend-review-run",
  "runId": "review-20261128-01",
  "stageId": "primary",
  "snapshotId": "captured-snapshot-id",
  "kind": "primary",
  "jobs": [{
    "id": "baseline-a",
    "agentName": "Frontend Reviewer",
    "description": "Review baseline correctness",
    "promptPath": "/tmp/frontend-review-run/baseline-a.txt",
    "promptSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "resultKind": "primary",
    "expected": {
      "packet_id": "baseline-a-packet",
      "snapshot_id": "captured-snapshot-id",
      "scope_id": "baseline-scope",
      "reviewer_id": "baseline-a-reviewer",
      "skill_used": "code-review-and-quality",
      "skill_path": "/installed/skills/code-review-and-quality/SKILL.md"
    }
  }]
}
```

`jobs` contains all required independent seats, not just the single illustrative seat above. Valid kinds are `primary`, `validation`, `final-manifest`, `repair`. Valid result kinds are `primary`, `validator`, `auxiliary`; only the exact three worker names from the coordinator roster are accepted. Every job requires matching `packet_id`, `snapshot_id`, `scope_id`; primary jobs also require reviewer/Skill identities; validator jobs require `pass_id`, `batch_id`, `draft_id`. The result kind determines mechanical response-shape checks, not review truth. For auxiliary jobs use the separate Azure response contract.

Plans containing validator jobs may include `"model": "Actual validator model name (actual-vendor)"` to override the configured validator model. Inspection-only plans need no model field. Attempt records use `modelSelection: "agent-configured"` for inspection jobs and `modelSelection: "explicit"` with the requested `model` for validators; inspect host Chat Diagnostics to confirm the model actually used.

IDs use 1–96 ASCII letters/digits/underscores/hyphens, starting with a letter or digit. Keep the same `runId` for the pinned snapshot and unique `stageId` for each logical stage. Keep a job's ID through evidence corrections so its disk-backed attempt history cannot reset the five-attempt cap. New independent seats have distinct IDs; retries never create seats. A run ID cannot be reused for a different repository/snapshot.

## Invoke and wait

Call `frontend-skill.frontend-review-dispatcher/runStage` (`frontendReview_runStage`) exactly once with:

```json
{"planPath": "/tmp/frontend-review-run/primary-plan.json"}
```

The Extension freezes all prompt bytes before starting any worker, then directly invokes Local `runSubagent` with the current Chat token. By default all ready jobs launch concurrently (`maxConcurrency=0`); a positive setting caps active attempts across stages in that Extension host. Queue/retry waiting does not consume slots. Each attempt has a configurable 15-minute timeout; execution failures, empty/error text and irrecoverably invalid responses wait 60 seconds before another attempt, at most five total. Output-panel progress is bookkeeping, not an intermediate main-agent result. The tool stays pending through the entire stage; do not poll by replaying its call.

Primary, coverage/claims and final-manifest are separate stages. Main-agent aggregation/deduplication happens after the primary barrier, then coverage and claim batches share one validation stage. Final-manifest runs after required validation/corrections and optional auxiliary status settle. Semantic blocked/degraded results or validator `valid=false` return for coordinator repair after the stage barrier; they are not blindly retried as transient network errors.

## Read the result

The tool returns only `runId`, `stageId`, `state`, a `manifest` descriptor (`path`, `id`, `sha256`, `size`) and a read instruction. It never concatenates worker outputs into the Chat result. Retrieve/verify the manifest first, then each per-job result and its raw/normalized artifacts in bounded chunks. For very large manifests, use a deterministic local JSON reader to enumerate slices of `jobs`; do not print the whole manifest or every worker result in a single tool response.

The manifest records every job, including failed/cancelled/unknown jobs, counts and the frozen plan reference. Per-job files contain the complete attempt history with errors and raw/normalized descriptors. Each attempt is saved immediately; the manifest is atomically published only after outcomes settle. `returned` means response transport/identities/shape succeeded: it does not establish complete coverage, reviewer independence, decisive evidence, `valid=true` or approval. Apply the existing contract/preflight/validator gates to the actual bytes. Never exclude final failures from quorum, reporting or validator inputs.

All content objects use the existing evidence helper's `objects/<sha256>` layout and SHA-256/byte-length descriptors. Normalized objects contain `record`, `transformations`, `raw_ref`. Attempt/start/stage files are write-once bookkeeping. Successful same-packet job results can be reused in later correction stages; failed histories retain their consumed attempts. Do not delete or overwrite the store before reporting/validation finishes. No automatic cleanup is performed.

## Interruptions and preflight failures

Missing Extension/tool/schema/worker/model, invalid paths/identities or changed prompt bytes block dispatch; do not simulate workers or launch them individually. An already reserved stage fails closed, including after a host crash: read its existing manifest or interruption record rather than launch it again. The deterministic stage directory is `<store>/dispatch/<runId>/stages/<stageId>`.

Timeout cancellation waits up to five seconds for the public tool call to settle before retrying. This observes the API boundary, not provider-side termination proof. If it remains unsettled, the job is `unknown`, its active lock remains, siblings are cancelled and new dispatch is blocked in that host. User cancellation likewise stops pending retries. Editor/Extension termination cannot guarantee background continuation; unfinished on-disk job locks/start records prevent silent duplicate work. Do not remove locks or change IDs to force a retry with unknown execution status. Required unresolved work means `Incomplete`, retaining confirmed findings.
