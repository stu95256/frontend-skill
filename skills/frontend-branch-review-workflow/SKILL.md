---
name: frontend-branch-review-workflow
description: Explicit-only frontend branch review.
license: MIT
---

# Frontend Branch Review Workflow

Review a committed frontend contribution before merge. Source defaults to the current branch; target defaults to `master`. Use [staged mode](../frontend-staged-review-workflow/SKILL.md) for index changes. Do not create a PR, merge or implement fixes.

Run **Frontend Review** as the top-level coordinator, or use a compatible top-level host with installed named workers and Frontend Review Dispatcher Extension. Missing required dispatch/worker capability means `Incomplete`.

## Prepare

Read the [shared contract](../frontend-staged-review-workflow/references/review-contract.md), [runtime](../frontend-staged-review-workflow/references/runtime-and-evidence.md) and [branch procedure](references/FRONTEND_BRANCH_REVIEW_WORKFLOW.md) once.

1. Resolve/fetch under the branch procedure and pin `source_sha`, `target_sha` and one `merge_base_sha`. Contribution is exclusively merge-base-to-source; target-only changes are integration context.
2. Batch independent captures and reuse frozen bytes. Exclude index/worktree/untracked content. Acquire changed files, relevant package/config/caller context and only risk-required dependency source.
3. Select baseline and evidenced specialists using [Skill routing](../frontend-staged-review-workflow/references/skill-routing.md). Prepare complete [seat packets](templates/subagent-prompt.md), two independent completed seats per required cell and finite invocation budgets.

## Review and finalize

Submit one frozen plan per stage to the [Extension batch tool](../frontend-staged-review-workflow/references/batch-dispatch.md); the main agent never launches individual workers or retries. Default submission launches all ready jobs, with 60-second waits between failed attempts, five total attempts per job and a configurable 15-minute timeout per attempt. Results are persisted outside the checkout; only the final stage-manifest reference returns after every job settles. Read its per-job results in bounded chunks, aggregate/deduplicate primary findings, submit coverage/claim validation together, then the final-manifest stage. That gate waits for all required children and settled auxiliary status. Use the runtime and [validator packet assembly](../frontend-staged-review-workflow/templates/validator-prompt.md).

Render [the Chinese report](templates/final-report.md) from the validated manifest. Later ref movement does not invalidate pinned objects; report reviewed SHAs without a final ref refresh.

Never edit the reviewed checkout, stage, commit, push, checkout, merge, rebase, reset or run mutating checks. Coordinator writes are limited to the external evidence store; only the procedure's explicit target fetch may update Git metadata.
