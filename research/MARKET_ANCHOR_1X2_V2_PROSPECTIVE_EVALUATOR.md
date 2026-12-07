# Original MARKET_ANCHOR_1X2_V2: guarded prospective evaluator

## Scope

This is a pure, research-only scoring helper for the already-preregistered
`MARKET_ANCHOR_1X2_V2_CURRENT_FORM_FORWARD_ONLY` cohort. It does not change
the frozen candidate, its 19 features, weights, imputer/scaler, lambda contract,
parent protocol, production artifacts, or any workflow schedule.

The helper has no Supabase, network, filesystem, or model-loading code. It
accepts normalized forecast-only rows, a set of completed fixture identities,
and a lazy outcome-loader callback. The callback is never invoked until at
least 30 **unique eligible completed Serie A prospective forecasts** match the
metadata-only completed-fixture set. The completed-fixture set must be accompanied by an explicit digest-bound attestation for the frozen identity-only query contract: source table `public.league_finished_results`, exact columns `match_date, home_team, away_team`, Serie A 2026/27 date bounds, a fixed query-contract SHA-256, the UTC capture/cutoff date, unique identity count and identity-set SHA-256. The evaluator rejects unknown attestation fields, any score/result-column claim, digest/count mismatches, and fixture identities on or after the date-only cutoff. This is a structural caller contract, not a claim that the pure helper cryptographically proves which upstream SQL actually ran; the capture caller must build the attestation directly from the metadata-only response. The production-facing `read_completed_fixture_gate(client)` samples the current UTC clock internally; callers cannot inject a backdated or future cutoff. The public reader also independently requires the owner live flag, the canonical repository on main, provider-cleared frozen-inference rights, and private artifact storage before its first Supabase query; the runner's own preflight is not the only guard. Its timestamp-controlled helper is reserved for offline tests. Its private timestamp-controlled helper exists only for deterministic offline tests. The Supabase reader requests the entire bounded identity set in one read-only PostgREST response (`range(0, 999)`), with an exact total count and deterministic ordering by the three identity columns. The returned row count must equal the exact count, and any set larger than 1,000 rows fails closed before an attestation is built. The reader never merges multiple HTTP page requests, avoiding cross-request page mixing. If the set ever exceeds the frozen bound, support requires a separately reviewed snapshot-capable read design; the bound must not be raised merely to make the gate pass. The reader also rejects repeated raw source identities after trimming and case-folding the original team labels, while still allowing distinct known aliases (for example, Atalanta BC and Atalanta) to collapse to one V2 canonical fixture.

## Eligibility checks before the outcome gate

Every row must carry the upstream `SOURCE_ARCHIVE_AND_PARENT_RUN_VERIFIED_BEFORE_QUOTE` evidence marker and attest the exact frozen candidate SHA, original
`active_lambda=0`, research-only `shadow_residual_lambda=1`, NO_BET status,
primary league, source artifact SHA-256 and parent-run SHA, and the ordered
timestamps:

`source observation <= archive creation <= successful parent completion < quote time <= forecast capture < kickoff`.

The separate cohort is pinned to main commit `9df6f63db10e0128aff89c38fb8c6d88703ef8b8`, frozen at
`2026-10-18T08:15:32Z`. Every accepted quote must be strictly later than that
commit time; pre-contract quotes (including the saved October 13 observations)
are ineligible even if their timestamps otherwise look valid. The fixture date
must also fall inside the frozen 2026/27 season (`2026-07-01` through
`2027-06-30`). These are fixed contract boundaries, not tuned thresholds.

The source observation-to-quote and quote-to-capture intervals must each be
within the preregistered 24-hour limits. The market vector must exactly match
the active lambda-zero fallback within the original 1e-12 invariant. Market,
frozen-incumbent, and lambda-one shadow vectors are all required. The helper
never loads or executes the production incumbent; it requires its already
recorded probability vector as a comparator. Incumbent evidence must also
attest the same league, canonical match date/home/away identity, and exact UTC
kickoff as the V2 forecast; missing or mismatched identity fails before the
lazy outcome callback. If the incumbent vector is unavailable, evaluation
fails closed rather than silently substituting the market.

Outcome/score fields are forbidden recursively in forecast-only payloads. The evaluator also enforces an exact allowlist for normalized top-level forecast fields and nested incumbent evidence; unknown fields fail closed even when their spelling is not in the current outcome-alias denylist. Regression tests prove unknown fields are rejected before the lazy outcome callback can run.

Duplicate provider event IDs and duplicate canonical fixture identities are
rejected.

## Gate and scoring

Below 30 matched completed forecast identities, the helper returns
`OUTCOME_READ_GATE_CLOSED`, no metrics, and `target_outcomes_read=false`;
the outcome callback is not called.

Only after the gate opens is the callback invoked once for exactly the matched
fixture identity set. It must return exactly one H/D/A label per requested
identity and no extras. Metrics follow the original V2 research scoring
convention in `market_anchor_1x2_v1.score_probabilities`:
- multiclass Brier = mean over events of the sum of three squared one-hot errors;
- LogLoss = mean negative natural log of the probability assigned to the
  observed class.

After the outcome gate opens, the evaluator also reports supplementary paired
fixture-level nonparametric bootstrap summaries for the shadow-minus-market
and shadow-minus-incumbent loss differences, separately for Brier and LogLoss.
Each of the four summaries uses 10,000 resamples with replacement from the
paired per-fixture loss differences, percentile 95% intervals, and fixed
integer seeds recorded in the output. The reported fraction of bootstrap means
below zero is only a descriptive resample frequency; it is not a p-value or
posterior probability. These intervals are supplementary only: they do not
change the 30-event gate, the frozen point-mean review signal, any model
parameter, or any promotion decision. This method was added before any
prospective target outcomes were read.

The review signal is true only if lambda-one shadow Brier **and** LogLoss are
each lower than both the de-vigged market and the frozen production incumbent.
It is diagnostic only. There is no fitting, selection, threshold tuning,
promotion, product publication, or betting.

## Supplementary market-only diagnostic

The full `evaluate_after_gate()` path remains unchanged: it requires a separately
pinned non-legacy incumbent and will not invoke the outcome callback without
that comparator. The frozen review signal still requires lambda-one shadow
Brier **and** LogLoss to beat both the de-vigged market and that incumbent.

A separate `evaluate_market_only_after_gate()` diagnostic is added for the
specific market-comparison question while no admissible incumbent is pinned.
It uses the **same** 30-unique-eligible-completed-prospective-forecast gate,
the same identity-only Supabase attestation, the same source/quote/kickoff
eligibility checks, and the same H/D/A scoring convention. It compares only
the exact de-vigged market vector (`active_lambda=0`) with the frozen
lambda-one V2 research shadow. It accepts no unpinned incumbent vector or
evidence and never substitutes another model.

After the 30-event gate opens, this supplementary path reports market and
shadow Brier/LogLoss plus paired fixture-level bootstrap summaries. It always
returns `review_signal=false`, marks the full three-way comparison unavailable,
and cannot promote, publish, bet, alter weights, or change the original V2
contract. Below 30 eligible completed forecasts it returns no metrics and does
not invoke the lazy outcome callback. This diagnostic is supplementary; it
does not amend the frozen policy's three-way review requirement.

The method and its tests are committed before any prospective target outcomes
are read. Synthetic tests are not live performance evidence.

## Exact lazy Supabase outcome reader

For the supplementary market-only path, the live bridge calls
`evaluate_live_market_only_from_supabase(client, forecast_rows, preflight=...)`.
It obtains the current UTC identity-only gate first, validates the returned
identity-bound source-preflight proof against every source archive SHA named by
the forecast rows, and only then passes a closure to the pure evaluator. A
no-op callback or incomplete archive map fails before the evaluator. Below 30
eligible completed prospective forecasts, the outcome closure is never called
and no result column is selected.

Only after the gate opens does the closure query the exact requested fixture
identities one at a time, selecting exactly
`match_date,home_team,away_team,result,persisted_at_utc` from the Serie A
2026/27 table. For each row, `persisted_at_utc` must be a valid ISO-8601
timestamp with an explicit UTC offset and must be strictly later than that
forecast's frozen `kickoff_utc`; a timestamp at or before kickoff, or one
without an explicit offset, fails closed. The persistence timestamp is used
only as post-kickoff outcome provenance, not as a model feature or selection
input. The reader does not select goal totals, scores, or unrelated fixtures.
It canonicalizes the existing Serie A aliases (including Atalanta BC), accepts
duplicate raw aliases only when their H/D/A labels agree, and rejects missing,
conflicting, malformed, or identity-mismatched rows. It is read-only and
returns exactly the identity-to-H/D/A mapping expected by the evaluator.

Synthetic integration tests prove that 29 eligible completed forecasts cause
zero result queries, while 30 cause exact identity+result-only queries and
never a score/goals selection. These tests are not live outcome evidence.

## Current blockers

There are two independent blockers; neither may be bypassed by substituting a
market vector or loading the legacy production model.

1. The current-form forward artifact does not yet emit a frozen-incumbent
   vector in its per-event preview. The evaluator requires that comparator as a
   separate, pre-existing vector.
2. The frozen policy names `FROZEN_PRODUCTION_INCUMBENT` but does not pin its
   exact model version and artifact SHA-256. Accordingly,
   `FROZEN_INCUMBENT_REFERENCE` remains unset and the evaluator returns
   `EVALUATION_BLOCKED_UNPINNED_INCUMBENT` without invoking the outcome
   callback, even if 30 eligible completed forecasts and a vector are supplied.
   Each row must also provide incumbent provenance (model version, artifact
   SHA-256, unique source-record ID, generation time, and history cutoff). The
   incumbent history cutoff must be no later than the authenticated V2 source
   observation, so the comparator cannot use historical information that was not
   available to the V2 source archive; it must also be no later than incumbent
   generation, and generation must be no later than the market quote. Legacy
   XGBoost incumbent evidence is rejected.

This is an additional fail-closed guard, not a change to the frozen model or
current cohort policy. Reopening the outcome gate requires a separately
approved prospective protocol amendment that pins a permitted, non-legacy
incumbent identity; do not silently edit the existing frozen policy in place.

No target outcome was read or scored while implementing or testing this
helper; all tests use synthetic forecasts/outcomes only.


## Safe live orchestration entry point

The supported live market-only bridge is `run_live_evaluation` in
`market_anchor_1x2_v2_prospective_evaluation.py`. The runner module no longer
exposes public live evaluator functions. The bridge imports the private
`_evaluate_live_market_only_from_supabase_unchecked` helper and supplies the
module-internal `_LIVE_RUNNER_INTERNAL_AUTHORITY` only after it has loaded and
verified the actual GitHub forward artifacts and source archives. A direct call
without the exact capability is rejected before caller inputs, the Supabase
identity gate, or outcome reads are touched. This capability is an accidental-
misuse guard, not a cryptographic boundary against arbitrary code executing in
the same Python process.

The runner obtains the completed-fixture identity set and digest-bound
attestation itself through the production metadata-only gate reader; callers
cannot inject a completed set, attestation, or cutoff.

The required source-preflight callback receives the frozen identity set, a
detached identity-only attestation, and the exact source-artifact ID → SHA-256
requirements derived from the forecast rows. It must return the versioned
`MARKET_ANCHOR_V2_SOURCE_PREFLIGHT_PROOF_V1` object containing the same
completed-fixture identity-set SHA-256 and a verified source-artifact SHA map.
The runner rejects a missing/no-op proof, a mismatched identity digest, or any
forecast-referenced archive not covered by the verified map before it calls
the pure evaluator or lazy outcome loader. The supported bridge supplies this
proof only after its existing GitHub artifact, parent workflow, embedded ZIP
SHA-256, source manifest and source-freshness checks succeed.

This proof contract is structural validation, not a cryptographic signature
over Python callables. The supported bridge is the reviewed producer of the
verified map; synthetic tests exercise no-op and incomplete-proof rejection.
If the identity gate fails, evaluation stops before the evaluator. If 30
eligible completed forecasts exist but the separately pinned non-legacy
incumbent is still absent, the evaluator returns
`EVALUATION_BLOCKED_UNPINNED_INCUMBENT` without reading any target outcome.
No model loading, fitting, selection, or production behavior is added.


## Real forward-artifact bridge and live market-only evaluation

The current-form forward workflow writes a GitHub Actions artifact named
serie-a-v2-current-form-forward-preview. The prospective evaluator now has a
separate read-only bridge for that exact artifact schema.

- It accepts only a completed, successful main run of the exact
  .github/workflows/serie-a-v2-current-form-forward-preview.yml workflow.
- It verifies the forward ZIP against the GitHub artifact SHA-256 and validates
  the run ID, head SHA, workflow path, branch, event and artifact time.
- It maps nested v2_preview and source_artifacts_used fields to the evaluator's
  strict normalized schema, including source parent run ID, SHA and completion
  time.
- The odds_snapshots source has commence_time_utc but no match_date. The adapter
  derives the date-only fixture identity from the UTC kickoff date. If this
  identity does not match the metadata-only completed-fixture gate, the event
  does not count; there is no team/date guessing fallback.
- Before any outcome loader can run, the live bridge independently rechecks
  source artifact metadata, embedded source ZIP SHA-256, successful source
  parent run, source manifest and current-form gate freshness relative to each
  quote time. The current Supabase gate query remains identity-only:
  match_date, home_team, away_team.
- Repeated forward artifacts can contain multiple quotes for one fixture. The
  separate frozen selection policy in
  experiments/market_anchor_1x2_v2_prospective_selection_policy.json selects
  the earliest eligible forecast capture per canonical fixture. Equal capture
  timestamps fail closed; one provider event ID mapping to two fixture
  identities also fails closed. This rule is outcome-independent and
  performance-independent and does not change the 30-event gate.
- The live workflow runs only after a successful main current-form forward run
  or an explicit manual dispatch on main. It has no schedule, makes no odds
  provider calls, writes nothing to Supabase and archives only metrics and
  provenance summaries, never raw outcomes.

The market-only path uses the existing frozen 30-primary-completed-event gate.
The runner first reads fixture identities only. Its lazy callback selects
exact target H/D/A outcomes only after 30 unique eligible prospective forecasts
intersect the completed-fixture set. Before that point the callback invocation
count remains zero. The output is a market-versus-original-V2-shadow Brier and
LogLoss diagnostic; it cannot emit a promotion decision.

The separate three-way review path remains blocked while no approved,
non-legacy frozen incumbent reference is pinned. This does not block the
market-only comparison requested for the original V2; the market-only path
does not fabricate an incumbent and does not revive the former XGBoost model.

No live outcomes were read during implementation. This is code/test readiness
only; actual market evaluation still requires eligible main-branch forward
artifacts with verified source archives and 30 completed primary forecast events.
