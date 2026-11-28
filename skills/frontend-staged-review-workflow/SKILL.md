---
name: frontend-staged-review-workflow
description: Explicit-only staged frontend review.
license: MIT
---

# Frontend Staged Review Workflow

Review only the captured staged contribution. Use [branch mode](../frontend-branch-review-workflow/SKILL.md) for committed changes. This workflow does not review its own documentation or implement fixes.

Run **Frontend Review** as the top-level coordinator, or use a compatible top-level host with the installed named workers and Frontend Review Dispatcher Extension. Missing required dispatch/worker capability means `Incomplete`; coordinator analysis cannot replace independent seats.

## Prepare

Read the [shared contract](references/review-contract.md) and [runtime](references/runtime-and-evidence.md) once. They own review gates and orchestration; do not copy their full contents into every assignment.

1. Follow [staged snapshot capture](references/staged-snapshot.md): freeze HEAD/unborn identity, raw index manifest and cached patch; reject unresolved stages. Empty staged contribution has nothing to review.
2. Select baseline and evidenced specialists using [Skill routing](references/skill-routing.md). Capture shared context once from pinned base/index blobs, excluding unstaged/untracked content.
3. Freeze complete seat packets using [the reviewer prompt](templates/subagent-prompt.md). Plan two independent completed seats per required Skill/file/hunk cell and finite primary/validator/auxiliary budgets.

## Review and finalize

Submit one external plan per stage through the [Extension batch tool](references/batch-dispatch.md); never dispatch individual workers from the main agent. The Extension launches all ready jobs by default, retries execution failures after 60 seconds for at most five total attempts, and applies a configurable 15-minute attempt timeout. It persists results and returns only a manifest reference after the whole stage settles. Read all per-job outcomes in bounded chunks. After primary aggregation/deduplication, submit coverage/claim validation together, then the final-manifest stage. Use [validator packet assembly](templates/validator-prompt.md); preserve required quorum and evidence.

Recheck HEAD and raw index identity before finalizing. A changed identity means `Incomplete` and a new run; worktree-only changes do not invalidate the snapshot. Return [the Chinese report](templates/final-report.md), retaining confirmed findings and material gaps even when incomplete.

Never modify the reviewed checkout or run mutating checks. Only the coordinator's separate temporary evidence store may receive review bookkeeping.
