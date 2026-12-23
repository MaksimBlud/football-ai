# Original V2 — StrikerAPI private prequote capture client

Status: **manual-only client / offline tests only / not authorized for a real request**.

This client is a follow-up to the offline validator in PR #1242. It binds the actual
HTTP request body, response-body bytes, local request/response timestamps, the
identity-only expected-game metadata and the validator result. The client does
not call StrikerAPI unless a caller explicitly supplies all of:

- a non-empty API key;
- an explicit HTTP session;
- one to ten game IDs;
- exact expected match identity, source date, quote time and target kickoff metadata;
- a private local directory outside the repository and GITHUB_WORKSPACE.

There is no CLI, workflow dispatch, schedule, cron, secret binding, automatic
retry, Supabase operation, GitHub artifact upload or API call in CI. The CI
workflow uses only a fake in-memory HTTP session.

## Capture and storage contract

- Fixed endpoint: POST https://mcp.strikerapi.com/v1/get_game.
- Fixed request body: exactly game_ids and league="seriea".
- The API key is sent only in the x-api-key header and is never written to disk.
- Redirects, non-200 responses, non-JSON content types, compressed responses,
  invalid or mismatched Content-Length, and responses over 4 MB fail closed.
- The exact request and response bodies are hashed before JSON validation.
- At capture time, the HTTP PreparedRequest method, fixed URL, exact body bytes,
  x-api-key presence/value, content type and identity encoding are checked against
  the bytes and key supplied by the caller.
- The existing PR #1242 validator enforces request/response SHA, exact batch
  identity sets, provider updated_at <= response capture, source capture
  strictly before every saved quote, each quote strictly before target kickoff,
  and the frozen prior-day source-date rule.
- The complete raw response is written only to an owner-only local directory
  outside the repository/workspace. It may contain provider odds fields; it must
  never be committed, uploaded as a GitHub artifact, copied to a public dataset,
  or sent to Supabase.
- A separate sanitized projection is stored beside the raw response. The
  validator removes odds/player/event payloads from that projection and keeps
  the four frozen card features blocked as
  BLOCKED_UNVERIFIED_CARD_SEMANTICS.
- Files are created write-once with owner-only permissions; the completed bundle
  is made read-only. verify_private_capture_bundle re-hashes the files and
  reruns the offline validator.

Verification itself is bounded: the manifest is capped at 128 KiB, the request at
8 KiB, the raw response at 4 MB, and the sanitized projection at 4 MB. It rejects
symlink/non-regular members, group/world-readable files or directories, and any
missing or unexpected bundle member before parsing or hashing file contents.
Reads use no-follow file descriptors, fixed-size chunks and before/after file identity
checks; the verifier does not call unbounded Path.read_bytes().

The local read-only permissions are not a cloud immutability guarantee. SHA-256
makes later changes detectable only if the manifest digest is anchored in a
separate trusted record. Do not describe this local bundle as cryptographically
immutable or as independently signed by StrikerAPI.

## What this does not prove

No real StrikerAPI batch response has been obtained or tested. The documented
single-match response and the assumed grouped data.games[] shape still need a
separately authorized low-cost live compatibility check. The client is not
called by any workflow. No feature vector is passed to the frozen V2 builder,
and this client cannot make the source eligible for the original 19-feature
contract while card-count semantics remain unresolved.

The original MARKET_ANCHOR_1X2_V2 candidate, 19 features, 20x2 weights,
active_lambda=0, shadow_residual_lambda=1, stability gate, prospective
outcome gate and production artifacts are unchanged.


## Exact-head workflow validation

The private source-capture workflow now checks out and verifies
`github.event.pull_request.head.sha` for pull-request events, and
`github.sha` for push events. It no longer tests only GitHub's synthetic
pull-request merge ref. The child transport-hardening branch is included in
the push filter so source-capture regressions run independently on its exact
head as well.
