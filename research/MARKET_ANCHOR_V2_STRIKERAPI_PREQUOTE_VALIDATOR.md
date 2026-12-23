# MARKET_ANCHOR_1X2_V2 — StrikerAPI pre-quote snapshot validator

## Purpose

This is an offline, fail-closed validator for one StrikerAPI `get_game` response representing a completed historical match used as prior-day input to the original frozen 19-feature V2 contract. It does not call StrikerAPI, read Supabase, write files, train, infer, or inspect a target event outcome.

The caller must preserve the exact response bytes in a private immutable artifact, compute SHA-256 over those bytes, record the local capture timestamp, and supply the actual market quote snapshot timestamp. This module verifies the bytes and temporal/identity contract and returns a sanitized stats-only projection.

## Required temporal contract

- `game.updated_at <= captured_at_utc < quote_time_utc < target_kickoff_utc`.
- `game.date < quote_time_utc.date()` using the V2 date-only UTC cutoff; same-day matches are rejected even if kickoff preceded the quote.
- `game.starts_at < quote_time_utc`.
- `game.status == final`.
- The game ID, season, date, stage, home team ID and away team ID must exactly match the identity-only `list_games` metadata supplied by the planner.
- The documented `list_games` response does **not** expose a `competition` field. The validator checks `game.competition` against `expected_competition`, which the caller must bind to the fixed `league=seriea` query scope; this is not a direct field-to-field match against `list_games`. The validator also requires the actual `get_game` request league argument to be passed explicitly as `request_league="seriea"`; the API otherwise defaults to `soccer`.
- `team_stats` must contain exactly one row for each expected team, with a matching `home` flag and keys for goals, corners, yellow cards and red cards. Null values remain null; they are never coerced to zero.

Points are derived from the two historical team-stat goal counts. The provider result string and game-level score fields are not used.

## Provider-schema caveats that remain fail-closed

- The current `get_game` example shows `team_stats[].red_cards`, but the documented response-field list does not enumerate that property explicitly. The validator still requires it and rejects a missing value; it must never silently replace a missing red-card count with zero. A real, separately authorized response or written provider confirmation is still required before claiming per-fixture completeness.
- The `get_game` OpenAPI response schema types `team_stats` rows generically rather than declaring every property. The example is evidence of the current shape, not a strict guarantee that every Serie A fixture contains every required field.
- `game.updated_at` is a provider record timestamp, not a per-field revision history. The provider says match stats can be overwritten and does not retain prior team-stat revisions. Retrospective pulls therefore cannot prove what a statistic contained at an earlier quote time; only a raw response captured and hashed before the quote can satisfy this validator's source-before-quote requirement.

## Excluded fields

The projection does not return the provider `odds` array, player rows, key events, game result, home/away score, attendance, venue or city. StrikerAPI odds are not the MARKET_ANCHOR market baseline; the baseline remains the saved market snapshot already used by the frozen model.

The receipt also records the explicit `request_league="seriea"`, target fixture kickoff and asserts the market quote was strictly pre-kickoff. The raw response hash covers the complete private provider response, including fields excluded from the projection. Do not publish or attach raw response artifacts to a public PR. The sanitized projection contains only match identity, timestamps and the four required team-stat counts plus derived points.

## Provider rights and timing limits

Current StrikerAPI Usage Rights documentation allows private storage, deriving values, research, backtesting and training your own models on every plan, including free. Commercial apps may show derived outputs, but raw dataset/feed/API redistribution, raw or bulk odds exports, competing services and presenting data as official league data remain prohibited. The account must remain open while a product continues serving users; the provider grants no league rights.

The current provider documentation has a material correction-log ambiguity that must remain fail-closed:

- The Data Timing and Rights page says the current record is overwritten without retaining prior full versions or a revision ID, but it also says that post-match changes to player and team counting statistics are recorded.
- The public `get_game_revisions` endpoint currently documents only final-score/status revisions and exposes only those fields in its response schema.
- `get_changes_since` lists a generic `correction` event type, but its public response schema does not define the field-level payload needed to map a correction to the exact home/away team-stat fields used by V2.

These statements may describe separate correction feeds, but the public schema does not establish that a returned correction can be joined to the exact `yellow_cards`, `red_cards`, `corners` or `goals` values used by this validator. `game.updated_at` is therefore only an ordering sanity check; it is not proof of a per-field revision trail. Do not claim that StrikerAPI has no counting-stat correction log, and do not claim that its generic correction feed proves the original V2 fields. Written provider clarification or a documented, field-level response example is still required.

A retrospective pull still cannot prove what the provider returned before an earlier quote. Only raw response bytes captured and SHA-256 hashed before that quote can prove the content received at capture time. The four card features remain blocked under `BLOCKED_UNVERIFIED_CARD_SEMANTICS`; this documentation correction does not change eligibility.

Official sources: https://strikerapi.com/docs/usage-rights, https://strikerapi.com/docs/timing-and-rights, https://strikerapi.com/docs/get-game, https://strikerapi.com/docs/get-game-revisions, https://strikerapi.com/docs/get-changes-since.

## Operational boundary

This PR adds only an offline validator and synthetic tests. It does not add an API client, credentials, Supabase integration, scheduled workflow, cron, paid provider request, or capture job. A separate authorization and private capture design is required before any free-plan credits are used. The existing credit planner is tracked in PR #1241; its 581-credit two-period estimate is a synthetic feature-detail plan, not an observed provider fixture union.

Original V2 features, weights, candidate, active_lambda=0 market baseline and shadow_lambda=1 research-only behavior are unchanged. No production `.pkl` is touched.

## Public-repository artifact visibility — hard storage gate

The source repository [MaksimBlud/football-ai](https://github.com/MaksimBlud/football-ai) is public. GitHub's official [Actions artifact REST documentation](https://docs.github.com/en/rest/actions/artifacts) states that anyone with read access to a repository can retrieve an artifact; its public-resource endpoints can be used without authentication. Because a public repository grants read access to the public, GitHub Actions artifacts here are **not a private storage destination**.

Therefore:

- Never upload raw StrikerAPI `get_game` response bytes, raw stats archives, or other provider payloads with `actions/upload-artifact` in this public repository.
- Never commit raw provider responses, attach them to public PRs, or publish them in releases.
- A SHA-256 digest proves byte identity, not access control or confidentiality.
- The validator's required private immutable artifact is **not yet provisioned**. A separate, user-authorized private storage target and its access/retention controls are required before any capture. Supabase writes remain prohibited; this PR does not select or create another storage service.
- The dedicated validation workflow remains offline-only and must not add provider credentials, provider HTTP calls, or artifact upload/download steps.

The offline regression suite now asserts that this workflow contains no provider endpoint/key and no Actions artifact upload/download. This is a guard on the test workflow, not proof that a future private storage system exists.

Official GitHub references: https://docs.github.com/en/rest/actions/artifacts and https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts.


## Frozen 19-feature input parity — stricter source validation

A direct source-code audit of the frozen builder `historical_football_signal_lab.py` (blob SHA `401b3a0893371bfa4a488ec92a4a54af2678c8f7`) and `serie_a_v2_asof_feature_manifest.py` (blob SHA `06393c494e454149e679b2a0826c194de94ed3f5`) found that the original `ALL_FOOTBALL` 19-feature contract uses only:

- `FTHG`, `FTAG`, `FTR`;
- `HC`, `AC`;
- `HY`, `AY`;
- `HR`, `AR`.

The frozen as-of manifest requires all nine source columns to be present, numeric, non-null and non-negative, and checks that `FTR` agrees with `FTHG/FTAG`. It does not silently impute missing raw match statistics. The previous validator's permissive null handling and acceptance of a `game.result` that contradicted `team_stats.goals` were therefore not faithful to the original input contract.

The validator now fails closed if any required team-stat field is null/missing, requires both game scores, checks those scores against the two `team_stats.goals` values, and checks `game.result` against the same H/D/A outcome before deriving points. These score/result fields are used only for consistency checks and remain excluded from the sanitized output. No feature definition, feature order, weight, scaler, imputer or candidate artifact was changed.

The provider's field-level semantics for `yellow_cards` and `red_cards` are still not documented well enough to establish equivalence to Football-Data `HY/AY` and `HR/AR`. The validator proves structural completeness and score/result consistency, not cross-provider statistical equivalence. Capture and model inference remain HOLD.
## Grouped get_game batch envelope — offline validation only

The current official get_game prose and OpenAPI contract both document game_ids as an alternative to game_id, with 1–10 IDs per request. The grouped response exposes data.games[], game_count and not_found; IDs not held are listed under not_found and are not charged. Each held match still costs the single-match 5 credits, so batching reduces HTTP request count but not per-match credits. Sources: https://strikerapi.com/docs/get-game and https://mcp.strikerapi.com/openapi.json.

validate_strikerapi_prequote_batch is an offline envelope validator layered over the existing single-match validator. It requires 1–10 unique requested IDs, explicit request_league="seriea", exact equality between requested and expected identity IDs, exactly one returned games[] item per requested ID, no unexpected or duplicate IDs, an empty not_found array when present, and a matching game_count when present. Every returned item is passed through the existing full score/result/stat completeness and per-target source-before-quote checks. One invalid or missing item rejects the entire batch.

Every single-match receipt also carries an explicit V2 feature-compatibility gate. It is currently false with status BLOCKED_UNVERIFIED_CARD_SEMANTICS and names the four frozen card-derived features (diff_yellow_5, diff_yellow_10, diff_red_5, diff_red_10). The batch receipt aggregates this gate and remains ineligible while any item is blocked. This does not alter the 19-feature contract or impute/replace card values; it prevents structural completeness from being mistaken for proven feature parity.

A second offline wrapper, validate_strikerapi_prequote_batch_exchange, validates the exact POST /v1/get_game request body bytes and SHA before validating the grouped response. It requires the OpenAPI request body to contain exactly game_ids and league, rejects game_id, extra fields/secrets, non-string or duplicate IDs, more than 10 IDs, a missing/default league, and a wrong method/path. It records request_started_at_utc and response_received_at_utc, requires request start not after response receipt, and uses response_received_at_utc as the source capture time. The exact request-body SHA is bound to the batch and each match receipt. Method/path/timestamps are still caller-supplied; the eventual HTTP client must bind them to the actual exchange and private immutable artifact.

The raw batch transport bytes are SHA-256 checked before JSON parsing. The exact batch SHA is attached to every per-match receipt as raw_response_sha256 and source_batch_sha256. Each extracted games[] item also receives a separately labelled canonical-JSON digest (source_item_canonical_sha256); that digest is explicitly not represented as a raw transport hash. Per-match quote and target-kickoff timestamps remain independent, while the capture timestamp is shared by the batch.

The OpenAPI response types each games[] item generically. The implementation therefore assumes each item has the documented single-match shape (game plus team_stats and optional provider fields); any other shape fails closed. No real batch response has been obtained or tested. Tests use synthetic fixtures only. No API request, key use, download or credit spend occurred, and this code does not provision private storage.

### Revision-history discrepancy — unresolved

The current Data Timing and Rights page says the provider records post-match changes to player and team counting stats, while the get_game_revisions endpoint page still describes final score/status revisions. The current OpenAPI response includes stat_changes[] with scope values player and team, but its request selector documents game_id and player_id and does not clearly specify how team-scope changes are retrieved. Sources: https://strikerapi.com/docs/timing-and-rights, https://strikerapi.com/docs/get-game-revisions, https://mcp.strikerapi.com/openapi.json.

Until the provider clarifies the request semantics and team-stat coverage, do not treat get_game_revisions as a complete substitute for a raw pre-quote capture. The existing source-before-quote and private immutable-storage requirements remain unchanged.



## Strict JSON interpretation (2026-12-23)

The source validator now rejects duplicate object keys at every nesting level, non-standard JSON constants (`NaN`, `Infinity`, `-Infinity`) and floating-point literals that overflow to non-finite values. This applies to single-match responses, grouped `data.games[]` responses and the exact POST request body. The raw transport SHA is still checked before parsing; strict parsing then prevents parser-dependent interpretation of the same hashed bytes. These checks are offline only and do not call StrikerAPI.
