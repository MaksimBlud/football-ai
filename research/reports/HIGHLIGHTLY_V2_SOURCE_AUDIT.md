# Highlightly — original MARKET_ANCHOR_1X2_V2 source-rights audit

**Review date:** 2026-12-03  
**Decision:** `HOLD_PROHIBITED_BETTING_USE_AND_UNVERIFIED_FREE_STATISTICS`  
**Scope:** documentation-only, offline audit. Original frozen V2 only.

## Executive finding

Highlightly is a technically interesting free-source candidate: its public Football API page advertises a $0 Basic plan with 100 requests/day, Serie A coverage and match statistics. Its documentation exposes a per-match statistics endpoint refreshed every five minutes.

However, the provider's Terms (last updated 3 November 2026) prohibit using its data to operate, facilitate or support gambling, betting, wagering, lottery or gaming operations (Section 7.3). This project is an original 1X2 market-comparison model intended for betting-related analysis. The general permission to store data and use it in applications/products (Section 6.1) does not override the specific prohibited-use clause. Therefore the source is **not approved for this project without explicit written permission**.

There is a second, independent evidence gap: no authenticated Basic-plan Serie A response was reviewed. Marketing pages and endpoint documentation do not prove complete 2026/27 free-plan coverage or exact parity with the frozen 19-feature inputs.

## 1. Positive technical evidence

Official pages reviewed:

- Terms: https://highlightly.net/terms/
- Football API: https://highlightly.net/football-api/
- API documentation: https://highlightly.net/football-api/documentation/
- Match statistics endpoint: https://highlightly.net/football-api/documentation/statistics/

The Football API page advertises:
- Basic plan at $0/month;
- 100 requests per day;
- Serie A among covered leagues;
- match statistics, including corners, cards, shots on target, possession and fouls.

The documentation exposes `GET /statistics/{matchId}` and describes a five-minute refresh interval. It also says plan entitlements affect returned data. No authenticated Basic response was reviewed, so free-plan field completeness remains unverified.

## 2. Rights blocker

The Terms page says it was last updated 3 November 2026.

- Section 6.1 permits storing data and using it in one's own applications, websites and products, while prohibiting resale, sublicensing or supplying raw/transformed data to third parties for their own use.
- Section 6.2 prohibits systematic extraction or re-use of a substantial part of the provider's database to create a competing service.
- Section 7.3 expressly prohibits using the service to transmit or use data to operate, facilitate or support any gambling, betting, wagering, lottery or gaming operation.

Because the original V2 project is a betting-market comparison model, the specific Section 7.3 restriction is decisive. No API request, account creation, data download or inference is authorized by this audit. A written provider clarification/permission is required before reconsideration.

## 3. Frozen 19-feature compatibility — schema only

The unchanged original V2 feature families require:
- points and goals for/against;
- corners for/against;
- yellow cards;
- red cards.

The public API documentation suggests a schema-level mapping may be possible, but exact Basic-plan Serie A coverage, all 19 rolling-window values, and 2026/27 completeness have not been verified. No feature substitution, new imputation, threshold change, refit or weight change is proposed.

## 4. Timing and SHA protocol — not activated

If written permission is obtained later, a future source-only capture would need to:
1. request only completed prior fixtures;
2. record request-start and response-received UTC times;
3. compute SHA-256 over exact raw response bytes;
4. store the archive privately;
5. only then obtain a separately authorized market quote;
6. enforce `source_response_received_at < quote_response_received_at < kickoff`.

The five-minute documentation refresh is not a per-field first-observed or correction timestamp. Client receipt time proves when this project received bytes, not when the provider first observed or last corrected each statistic.

No raw provider response was obtained, so no provider-data SHA is claimed. No raw policy-page bytes were downloaded either; no policy-page SHA is claimed.

## 5. Frozen candidate and market invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Candidate Git blob: `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Original feature builder Git blob: `401b3a0893371bfa4a488ec92a4a54af2678c8f7`.
- Exactly 19 ordered features; weight matrix 20×2.
- `active_lambda=0`; `shadow_lambda=1`.
- Historical stability gate remains FAILED.
- Preregistered 30-primary-completed-event outcome gate remains CLOSED.
- Highlightly odds are not used; the original multi-book market anchor is unchanged.

## Decision

**HOLD — do not integrate, create an account/key, download data, schedule capture or run inference.** Reconsider only after explicit written permission for this project's betting-related research use and a separately verified free-plan Serie A statistics response. Even then, use the provider only as a feature-source candidate, never as a replacement market anchor.
