# Bounded recovery

Coordinator only; consult on failure. Use counters/caps declared before dispatch. Recovery never changes snapshot, quorum, independence or raw-evidence requirements.

| Failure class | Allowed action per original seat/batch lineage |
|---|---|
| BOM/whitespace or one unambiguous complete fenced JSON object | One lossless local normalization; retain raw; no worker call |
| Transient tool failure, completed timeout, throttling or empty/no-output | Up to two fresh stateless invocations with full packet; honor host retry hints |
| Missing pinned context/criteria, incomplete inspected cells or inaccessible handoff | One evidence repair and at most one redispatch of affected work; retain unrelated successes |
| Truncation, irreparable serialization or excessive context/output | One split/replan generation into complete bounded groups; preserve full quorum/required IDs |
| Conflicting identities, corrupt bytes or foreign evidence | Quarantine and verify origins; no unchanged retry. Changed snapshot requires a new run |
| Permission/tool/credential unavailable | Record deterministic blocker; no unchanged retry; continue independent work |

Classify `blocked`/`degraded` by actual cause. A valid completed zero-finding result needs no retry. Do not guess missing content or use a formatter worker to invent it. A transport failure followed by missing evidence consumes both class allowances within the declared total cap.

Shards/replacements inherit consumed counters and split depth. Retire parent partial coverage rather than count parent plus children. Never duplicate a still-running/unknown-outcome call or invent wait/resume/cancel APIs. Log failure class/action, lineage, attempts, counters and accepted raw/normalized refs. Exhausted required work remains `Incomplete`.

One separately budgeted corrected-draft cycle is allowed per logical validator pass. Semantic disagreement uses that cycle, not a transport retry. Changed finding fields/disposition/evidence invalidate affected claim decisions in every pass; changed accepted seat inputs invalidate affected coverage decisions. Revalidate changed bundles and the final manifest; reuse only unchanged inputs within this run. Further unresolved correction or exhausted cap means `Incomplete`.

The optional Azure worker instead gets at most one transient retry, then a disclosed skip. No additional confirmation is needed for authorized read-only recovery or temporary evidence bookkeeping.
