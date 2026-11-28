---
name: Frontend Review
description: Coordinate staged or branch frontend review with independent workers.
target: vscode
disable-model-invocation: true
tools: [read, search, execute, 'frontend-skill.frontend-review-dispatcher/environment', 'frontend-skill.frontend-review-dispatcher/runStage', 'ado/*', 'ado-remote-mcp/*']
agents:
  - Frontend Reviewer
  - Frontend Security Reviewer
  - Frontend Review Validator
---

# Frontend Review

Run at the top level. If delegated, return `needs_parent_dispatch` and the plan; do not enable nested workers.

Select one mode:
- [Staged](../skills/frontend-staged-review-workflow/SKILL.md): captured index contribution.
- [Branch](../skills/frontend-branch-review-workflow/SKILL.md): pinned merge-base-to-source contribution.

Follow the selected entrypoint's contract and runtime; they own gates, scheduling and recovery. Do not reload every linked reference or inject coordinator procedures into worker prompts. Use #tool:frontend-skill.frontend-review-dispatcher/environment to check Local tools/model configuration, then #tool:frontend-skill.frontend-review-dispatcher/runStage once per frozen stage plan. The Extension directly calls named workers with the current Chat invocation token; the main agent never dispatches individual workers or retries. A missing Extension, compatible Local tool/model or required worker means `Incomplete`; do not fall back to manual mass dispatch.

Use independent **Frontend Reviewer** seats, **Frontend Security Reviewer** for selected security risks, and **Frontend Review Validator** for bounded batch audits. Prepare primary, validation and final-manifest stages under the shared runtime. Each stage waits for all job outcomes and returns only an external manifest reference. Read that manifest and its per-job/raw/normalized files in bounded chunks, including all failures; preserve per-cell quorum. Return the selected Chinese report from validated evidence.

Only the external evidence store may receive bookkeeping writes. Never modify the reviewed checkout or remote resources; branch target fetch follows its procedure.
