# StrikerAPI public rights and timing re-check — 2026-12-29

Scope: public documentation only for the original frozen `MARKET_ANCHOR_1X2_V2` source-candidate audit. No account login, API request, key use, data download, credit spend, Supabase operation, feature calculation, inference, training, or target-outcome read occurred.

## Usage rights and controlling terms

Reviewed:
- https://strikerapi.com/docs/usage-rights
- https://strikerapi.com/terms

The Usage Rights page says its summary restates the Terms and adds no terms; the Terms control if they differ. It states that storage while the account is open, internal research/backtesting, and training one's own models are allowed on every plan, including Free. It also permits commercial apps to show derived statistics, forecasts and probabilities, and individual data points in the user's own app/dashboard.

The same page and Terms prohibit passing the provider data on as a standalone dataset, feed, file or API, and prohibit raw/bulk redistribution of odds, lines or prices. The Terms prohibit scraping outside the API/MCP and bypassing rate limits or credit metering. Terms page metadata: effective 2026-10-17; last updated 2026-12-07.

**Critical qualification:** Terms section 9 says StrikerAPI assembles public websites/feeds, open datasets and paid-provider data, is not the original producer of sports facts, and third-party sources may limit use; those limits must be passed through. The grant is only to the extent StrikerAPI is allowed to grant it. The public documentation does not publish an upstream source list per dataset. Therefore the general provider permission is not proof of upstream rights for every Serie A team-stat field or a project-specific upstream clearance.

## Point-in-time and revision limitations

Reviewed:
- https://strikerapi.com/docs/timing-and-rights
- https://strikerapi.com/docs/list-games
- https://strikerapi.com/docs/get-line-at-time

The timing guide says current match/stat records can be corrected and overwritten; a complete per-record revision history is not available. For strict odds point-in-time use, `captured_at` must be known and `minutes_before_scheduled_start > 0`; `is_pregame=true` alone can include a capture after scheduled kickoff, and a null `captured_at` can mean a closing price was loaded after the match with unknown capture time.

The `list_games` documentation says its `summary` covers every final match matching the filters, not only the current page. An outcome-blind fixture collector must not rely only on `status=scheduled` or inspect aggregate summaries without a narrowly verified filter contract; score/result fields must be excluded from the capture projection and response handling.

`get_line_at_time` is documented as 5 credits per call and returns per-book `at_time` and separate `closing` blocks. Only the `at_time` capture with a known capture timestamp strictly before scheduled kickoff can be considered a candidate pre-match observation; the closing block is not a substitute for the requested as-of observation.

## Binding decision for the V2 source candidate

Keep `decision=HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED`, `source_capture_allowed=false`, `frozen_inference_allowed=false`, and `project_model_training_allowed=false` for this candidate until independent evidence resolves:
- upstream rights for the specific Serie A statistics used;
- per-fixture and per-field completeness;
- yellow/red-card counting and second-yellow semantics;
- provider first-observed / correction provenance;
- exact source receipt, immutable private archive SHA, completed source-run time, quote time and kickoff ordering.

This is not a claim that StrikerAPI forbids model training; its public Terms expressly permit research and training within the stated limits. The HOLD is caused by unresolved third-party source rights and technical/source-timing parity, not by the provider's general Free-plan permission.

No raw odds, source data, match scores, results, settlement, or protected 2026/27 outcomes are included in this note.


## Free-credit top-up semantics clarified 2026-12-29

Terms section 4 says a new account starts with 500 free credits. After each monthly signup anniversary, within about three days, the balance is topped up to 500 only if the email is verified, there is no active or past-due paid subscription, and the total balance is below 500. The allowance does not stack or roll over. Therefore `500 monthly credits` is a conditional balance top-up target/cap, not a guaranteed fresh grant of 500 credits each month. No account balance was inspected and no credits were spent.
