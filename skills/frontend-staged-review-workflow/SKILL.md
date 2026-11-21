---
name: frontend-staged-review-workflow
description: Explicit-only staged frontend review.
license: MIT
---

# Frontend Staged Review Workflow

Review only the captured staged contribution. Use [branch mode](../frontend-branch-review-workflow/SKILL.md) for committed changes. This workflow does not review its own documentation or implement fixes.

Run **Frontend Review** as the top-level coordinator, or use a compatible top-level host with the installed named workers. Required workers unavailable means `Incomplete`; coordinator analysis cannot replace independent seats.

## Prepare

Read the [shared contract](references/review-contract.md) and [runtime](references/runtime-and-evidence.md) once. They own review gates and orchestration; do not copy their full contents into every assignment.

1. Follow [staged snapshot capture](references/staged-snapshot.md): freeze HEAD/unborn identity, raw index manifest and cached patch; reject unresolved stages. Empty staged contribution has nothing to review.
2. Select baseline and evidenced specialists using [Skill routing](references/skill-routing.md). Capture shared context once from pinned base/index blobs, excluding unstaged/untracked content.
3. Freeze complete seat packets using [the reviewer prompt](templates/subagent-prompt.md). Plan two independent completed seats per required Skill/file/hunk cell and finite primary/validator/auxiliary budgets.

## Review and finalize

Dispatch all ready primary seats together under the runtime's capacity rules. Process available results once; audit closed coverage groups while other review continues. After deduplication, run independent coverage/claim batches concurrently, then the final-manifest gate. Use [validator packet assembly](templates/validator-prompt.md); preserve required quorum and evidence.

Recheck HEAD and raw index identity before finalizing. A changed identity means `Incomplete` and a new run; worktree-only changes do not invalidate the snapshot. Return [the Chinese report](templates/final-report.md), retaining confirmed findings and material gaps even when incomplete.

Never modify the reviewed checkout or run mutating checks. Only the coordinator's separate temporary evidence store may receive review bookkeeping.
