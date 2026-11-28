# Bounded recovery

Coordinator only; consult on failure. Use counters/caps declared before dispatch. Recovery never changes snapshot, quorum, independence or raw-evidence requirements.

| Failure class | Allowed action per original seat/batch lineage |
|---|---|
| BOM/whitespace or one unambiguous complete fenced JSON object | One lossless local normalization; retain raw; no worker call |
| Tool failure, random interruption, acknowledged timeout, throttling, empty/no-output or invalid serialized response | Extension retries the complete frozen packet after 60 seconds; at most five total attempts including the first |
| Missing pinned context/criteria, incomplete inspected cells or inaccessible handoff | One evidence repair and at most one redispatch of affected work; retain unrelated successes |
| Truncation, irreparable serialization or excessive context/output | One split/replan generation into complete bounded groups; preserve full quorum/required IDs |
| Conflicting worker response identities | Retain/quarantine raw output; reject it as a failed response within the same five-attempt cap; never count its coverage/findings |
| Corrupt frozen source/packet bytes, foreign evidence or changed snapshot | Block and verify origins; no unchanged retry. Changed snapshot requires a new run |
| Permission/tool/credential unavailable | Record deterministic blocker; no unchanged retry; continue independent work |

Classify `blocked`/`degraded` by actual cause. A well-formed blocked/degraded response or negative validator decision returns to the main agent after its stage settles for evidence repair/adjudication; it is not a transient failure. A valid completed zero-finding result needs no retry. Do not guess missing content or use a formatter worker to invent it. Execution retries are owned by the Extension, never individual main-agent calls. Keep the same run/job ID for corrections so prior attempts consume the five-attempt limit. Preflight configuration failures block before dispatch; user cancellation stops retries.

Shards/replacements inherit consumed counters and split depth under the coordinator's finite lineage caps. Retire parent partial coverage rather than count parent plus children. Never duplicate a still-running/unknown-outcome call or invent wait/resume/cancel APIs. Default attempt timeout is 15 minutes, configurable. The Extension cancels on timeout and allows a bounded 5-second settlement acknowledgement; an unsettled call keeps its job lock, interrupts the stage and prevents further dispatch. Preserve that state for inspection rather than deleting locks to force retries. Log failure class/action, lineage, attempts, counters and accepted raw/normalized refs. Each attempt is recorded immediately; only the fifth execution failure is terminal `failed`. Exhausted required work remains `Incomplete`.

One separately budgeted corrected-draft cycle is allowed per logical validator pass. Semantic disagreement uses that cycle, not a transport retry. Changed finding fields/disposition/evidence invalidate affected claim decisions in every pass; changed accepted seat inputs invalidate affected coverage decisions. Revalidate changed bundles and the final manifest; reuse only unchanged inputs within this run. Further unresolved correction or exhausted cap means `Incomplete`.

The optional Azure worker uses the same five-attempt execution policy, then a disclosed skip. No additional confirmation is needed for authorized read-only recovery or temporary evidence bookkeeping. Results and errors are file-backed; the stage tool returns only the completed manifest reference for bounded main-agent reads.
