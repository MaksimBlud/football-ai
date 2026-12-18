# 5DollarFootballAPI official re-check — 2026-12-18

**Decision: HOLD — do not integrate, create an account/key, activate Community Access, call the API, or archive provider data.**

This is a documentation-only review of the provider's current first-party pages. No API endpoint, account, key, sample response, or match-level dataset was requested.

## Current official plan and terms evidence

- The Terms page says **Last updated: December 2026**. It permits use in commercial products, including models and internal tools, and caching API responses. Public-facing products on Free/Community/Education must provide linked attribution; raw-feed resale or redistribution is prohibited.
- The pricing page describes Free as $0, 60 requests/hour, the top five leagues, Bet365 markets, and the last three months of results. It does not explicitly enumerate full historical match-statistics entitlement.
- Community Access is also $0 and advertises 300 requests/hour and 12 months of results/history, but requires the account holder to choose a qualifying category and country pack. No eligibility statement or activation was made here.
- The dedicated Serie A product page claims that statistics and odds are included in Free.
- The measured Serie A data-quality page labels the competition **Pro and Ultra**, despite reporting aggregate coverage for corners, half-time corners, corner line, odds, events, live statistics and cards.

The Free statistics entitlement is therefore still internally inconsistent across the provider's own pages. The aggregate data-quality page is not an authenticated Free/Community response and does not prove that the required fields are returned under the project's actual plan.

## Frozen 19-feature requirements

The original candidate remains unchanged at SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6` and uses these 19 ordered inputs:

1. `diff_points_5`
2. `diff_points_10`
3. `diff_points_venue5`
4. `diff_goals_for_5`
5. `diff_goals_for_10`
6. `diff_goals_against_5`
7. `diff_goals_against_10`
8. `diff_corners_for_5`
9. `diff_corners_for_10`
10. `diff_corners_against_5`
11. `diff_corners_against_10`
12. `diff_yellow_5`
13. `diff_yellow_10`
14. `diff_red_5`
15. `diff_red_10`
16. `diff_goals_for_venue5`
17. `diff_goals_against_venue5`
18. `diff_corners_for_venue5`
19. `diff_corners_against_venue5`

The provider's public Serie A material describes goals, corners and cards, which are relevant field families. Its fixture-statistics endpoint documentation specifically describes **live** attacks, shots, possession and xG. The reviewed public docs do not establish exact historical response keys, points derivation, yellow/red/second-yellow semantics, null-versus-zero handling, per-fixture Free-plan completeness, or complete last-5/last-10/venue-5 windows. No field mapping or feature calculation is authorized.

## Provenance and rights blockers

- The Terms permit caching, but do not identify upstream competition-data licensors or establish their field-level sublicensing authority.
- No explicit private raw-archive retention period after plan expiry was found.
- The reviewed docs publish update/freshness measurements, but no per-fixture first-observed timestamp or correction history suitable for proving provider-side first observation.
- A future authorized collector could prove only that the project possessed exact response bytes before a quote by storing the raw body, request parameters without credentials, response headers, local receipt UTC and SHA-256 in private storage. That would not prove when the upstream source first observed or corrected a record.
- Free's three-month results window is shorter than a full season. Community's 12-month window may be more useful for rolling history, but account-holder eligibility and actual entitlement must not be self-attested by automation.

## Access-control incident — 2026-12-18

During this documentation review, the dedicated Serie A product page was opened again even though the earlier 2026-12-10 audit had already recorded an instruction not to revisit it before the outcome gate. The returned page included a section displaying individual current-season results. Those result values are not transcribed, extracted, calculated, saved, or used in this audit or in V2. This is recorded as a second access incident. Do not reopen that page or use any displayed result content before the preregistered target-outcome gate is satisfied.

## Safety and frozen contract

- Original candidate SHA, ordered 19 features, 20×2 weights, scaler/imputer, training fingerprint and cutoff remain unchanged.
- `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only.
- Historical stability gate remains FAILED; prospective target-outcome gate remains CLOSED at 0/30.
- No account/key, provider API request, source download, feature calculation, inference, training/refit, paid request, Supabase write/DDL, production `.pkl` change, promotion, bet, or main update.
- Supabase was queried once for future Serie A odds metadata only; no odds values or outcome columns were selected.

**Final decision: `HOLD_FREE_PLAN_ENTITLEMENT_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED`.** No integration is permitted from this documentation evidence alone.
