---
name: frontend-branch-review-workflow
description: Explicit-only frontend branch review.
license: MIT
---

# Frontend Branch Review Workflow

Review a committed frontend contribution before merge. Source defaults to the current branch; target defaults to `master`. Use [staged mode](../frontend-staged-review-workflow/SKILL.md) for index changes. Do not create a PR, merge or implement fixes.

Run **Frontend Review** as the top-level coordinator, or use a compatible top-level host with installed named workers. Required workers unavailable means `Incomplete`.

## Prepare

Read the [shared contract](../frontend-staged-review-workflow/references/review-contract.md), [runtime](../frontend-staged-review-workflow/references/runtime-and-evidence.md) and [branch procedure](references/FRONTEND_BRANCH_REVIEW_WORKFLOW.md) once.

1. Resolve/fetch under the branch procedure and pin `source_sha`, `target_sha` and one `merge_base_sha`. Contribution is exclusively merge-base-to-source; target-only changes are integration context.
2. Batch independent captures and reuse frozen bytes. Exclude index/worktree/untracked content. Acquire changed files, relevant package/config/caller context and only risk-required dependency source.
3. Select baseline and evidenced specialists using [Skill routing](../frontend-staged-review-workflow/references/skill-routing.md). Prepare complete [seat packets](templates/subagent-prompt.md), two independent completed seats per required cell and finite invocation budgets.

## Review and finalize

Submit all ready primary seats together before waiting; refill host-limited capacity on completion. Process returned results once, pipeline closed-group coverage audits, then run independent coverage/claim batches concurrently after deduplication. The final-manifest gate waits for required children and settled auxiliary status. Use the runtime and [validator packet assembly](../frontend-staged-review-workflow/templates/validator-prompt.md) rather than duplicating their rules.

Render [the Chinese report](templates/final-report.md) from the validated manifest. Later ref movement does not invalidate pinned objects; report reviewed SHAs without a final ref refresh.

Never edit the reviewed checkout, stage, commit, push, checkout, merge, rebase, reset or run mutating checks. Coordinator writes are limited to the external evidence store; only the procedure's explicit target fetch may update Git metadata.
