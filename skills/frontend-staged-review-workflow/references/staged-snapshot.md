# Staged snapshot capture

Coordinator only; read for staged mode. Use the runtime's byte-preserving evidence transport.

1. Capture HEAD commit or explicit unborn-HEAD marker and raw NUL-delimited `git ls-files --stage -z`. Reject nonzero index stages.
2. Capture `git diff --no-ext-diff --no-textconv --cached --find-renames --full-index`, NUL-delimited name-status, stat and diff-check. Use captured HEAD SHA as explicit base when it exists; unborn HEAD uses Git's normal cached empty-base behavior.
3. Capture HEAD/index manifest again. Require identical before/after identities and old/new patch blobs matching the captured base/index. Retry acquisition once on change; repeated change means `Incomplete`.
4. Compute `snapshot_id` from base identity, raw manifest and patch, with byte lengths/separators. Retain all captured index blob IDs, including unchanged package/lock/config context.
5. Read index content with `git cat-file blob <captured_blob_sha>` and removed/pre-change content from the captured base. Never substitute current files or let a worker rerun a live cached diff.
6. Recheck HEAD/raw manifest before finalizing. A change invalidates this run; report `Incomplete` and require a fresh run without mixing outputs. Worktree-only changes do not invalidate index identity.

Status is advisory and may be omitted with a reason if safe acquisition is unavailable. Never trigger configured clean/process filters or lazy-fetch missing objects. Empty staged contribution has nothing to review.
