# Mechanical preflight input

Coordinator only, when using [review_preflight.py](../scripts/review_preflight.py). It reads files and prints JSON; it does not execute Git, write files or validate claim truth. Run with the selected Python interpreter:

```text
<python> <skill>/scripts/review_preflight.py --plan <external-store>/preflight-plan.json
```

The adapter is coordinator-owned, not additional worker output requirements:

```json
{
  "snapshot_id": "snapshot-1",
  "git_identities": {"source_sha": "pinned-source-sha"},
  "evidence_ids": ["verified-source-1"],
  "required_cells": [{"cell_id": "baseline:file:hunk", "skill_used": "code-review-and-quality"}],
  "assignments": [{
    "seat_id": "seat-a", "reviewer_id": "reviewer-a-attempt-1",
    "packet_id": "packet-a", "scope_id": "scope-a",
    "skill_used": "code-review-and-quality", "skill_path": "/installed/skill/SKILL.md",
    "assigned_cells": ["baseline:file:hunk"],
    "raw_path": "objects/exact-returned-output", "raw_sha256": "receipt-sha256", "raw_size": 123
  }]
}
```

Supply actual snapshot/identities, paths and receipt hash/byte length; relative raw paths resolve against the plan. List all required cells for the audited group, their selected Skill, and one chosen final attempt per unique seat/reviewer. A retry never creates another seat. The one-seat example intentionally has a quorum gap; a complete group needs two independent eligible seats per cell. Evidence IDs must be coordinator-verified; newly returned evidence must be captured before acceptance.

Persist raw output before this call. The report carries raw hash/size, normalized records/logs, input identity checks and computed per-cell counts. Store it separately as immutable normalization/preflight evidence; validators still inspect original raw and source artifacts. Exit 0 means mechanical completeness, 1 means ineligible records/gaps, 2 means invalid plan/input. None means review approval. Scope, criteria claims, optional contradictory echoes/counts and basic finding references are checked; semantic proof, full finding-field validity, artifact origins and actual reviewer independence remain validator duties.
