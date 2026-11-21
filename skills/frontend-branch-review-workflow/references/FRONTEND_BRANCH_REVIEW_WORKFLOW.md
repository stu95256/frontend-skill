# Frontend Branch Review Procedure

This document owns branch Git scope. Use the [contract](../../frontend-staged-review-workflow/references/review-contract.md) and [runtime](../../frontend-staged-review-workflow/references/runtime-and-evidence.md) for review gates, preparation, parallel dispatch and validation.

## Resolve and pin refs

Source defaults to current branch; detached HEAD without explicit source requires clarification. Target defaults to `master`. Reject refs starting with `-` and resolve quoted inputs using `git rev-parse --verify --end-of-options "${REF}^{commit}"`. All subsequent evidence reads use resolved object IDs.

For a named shared target with known remote and permitted network access, fetch exactly that target. For default origin/master, use `git fetch --no-tags origin master` and immediately pin the fetched commit from `FETCH_HEAD`; this fetch need not update origin/master. Honor fetch opt-outs and explicit pinned commits/tags; never guess a remote for local-only/ambiguous refs. Without fetch, record freshness as unverified unless deliberately pinned. No forced updates, pruning or pushes.

Resolve repository root, current branch/remote metadata and source concurrently where independent; effective target resolution follows fetch. Then run `git merge-base --all <target_sha> <source_sha>`. Require exactly one base. Missing refs, no base or multiple bases without an explicit integration strategy mean `Incomplete`. Equal SHAs or source being an ancestor of target have no new contribution; an empty endpoint diff alone does not prove that.

## Capture contribution and context

After pinning all three SHAs, batch these independent reads through the byte-preserving evidence store:

```text
git log --reverse --format='%H%x09%s' <merge_base_sha>..<source_sha>
git log --reverse --format='%H%x09%s' <merge_base_sha>..<target_sha>
git diff --no-ext-diff --no-textconv --find-renames --name-status -z <merge_base_sha> <source_sha>
git diff --no-ext-diff --no-textconv --find-renames --stat <merge_base_sha> <source_sha>
git diff --no-ext-diff --no-textconv --check <merge_base_sha> <source_sha>
git diff --no-ext-diff --no-textconv --find-renames --full-index <merge_base_sha> <source_sha>
```

Snapshot identity binds the three SHAs and captured patch. Retain refs, target freshness, commit movement, changed paths/rename mappings, stat/check results and source provenance. Index/worktree/untracked content is out of scope.

Read complete changed source/base files and relevant package/lock/config/caller contracts with `git show <pinned_sha>:<path>`. Capture target context where target movement can affect the contribution. Do not prefetch the entire repository at three commits; expand when an assigned question requires it. Target-only changes are context, not source findings without an interaction introduced/worsened by the contribution.

An optional supported `git merge-tree <merge_base_sha> <target_sha> <source_sha>` gives limited textual integration evidence, not proof of merge/application success. Never perform an actual merge or create a worktree for this review. Optional analysis/description acquisition can overlap preparation; required evidence must be ready for its affected assignment.

## Finalize pinned identities

Follow the shared runtime's concurrent reviewer and bounded-validator pipeline. Use [the branch scope adapter](../templates/subagent-prompt.md) and [Chinese report](../templates/final-report.md).

Later ref movement does not invalidate pinned commits. Report source/target/merge-base SHAs, snapshot and material freshness/integration/visual limits. Do not re-fetch or recalculate refs/merge-base to finish the run; reviewing a newer tip requires a new run.
