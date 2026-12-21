# Sports Data Vault — original MARKET_ANCHOR_1X2_V2 source-candidate audit

**Review date:** 2026-12-21 UTC  
**Decision:** `HOLD_FREE_SAMPLE_WINDOW_AND_UPSTREAM_RIGHTS_UNVERIFIED`  
**Scope:** public dataset/pricing and terms pages only. No account, key, API request, sample download, dataset row, source archive, Supabase source-candidate read, feature calculation, inference, training or metric calculation was performed.

## Potential relevance

The public football dataset page advertises match statistics including possession, corners, shots, cards, crosses and throw-ins, plus 42 team statistics per half for major leagues. The page says competition coverage is complete from September 2026 and that Europe's top five leagues are complete back to August 2025, while other competitions may be partial.

The page advertises a **free sample covering the last seven days**. The full archive is listed at **US$99 one-off**, a monthly plan at **US$10/month**, and single-season files at **US$19**. The monthly plan includes raw daily football snapshots. The dataset page says files are rebuilt daily at 09:00 Hong Kong time with the previous day's data.

This is a potentially relevant research source, but the free seven-day sample is not a full historical/current-season archive. It cannot be assumed to provide the 10-match and venue-specific 5-match history needed by the frozen V2 feature builder at initial onboarding. Accumulating a private daily archive would require a separately authorized and reliable capture process; this audit did not do that.

## Rights

The dataset page summarizes the licence as **single-user research use**, with no redistribution, resale or public re-hosting. The terms page says purchased files are licensed to the purchaser for research and internal analysis; files or substantial parts may not be redistributed, resold, sublicensed, published or re-hosted. It says derived works that do not reproduce substantial portions of the data belong to the user.

The same terms page says the data is collected by an automated pipeline from publicly accessible web pages and public market APIs, is provided without warranty, and that Sports Data Vault is **not affiliated with, endorsed by or licensed by Livescore, Polymarket or any other source**.

The public terms therefore do not establish that the compiler has all upstream rights needed for this project's source capture and intended model research. The precise terms applicable to the free sample are not separately explained in the reviewed terms section. No permission from upstream sources was found. Do not treat free access or the compiler's single-user research statement as proof of upstream authorization.

## Point-in-time provenance and exact V2 feature suitability

- Daily rebuild time is documented as 09:00 Hong Kong time (01:00 UTC), using the previous day's data.
- The reviewed public pages do not document per-match or per-field first-seen timestamps, immutable capture receipts, or correction history.
- A local receipt timestamp and SHA-256 of exact downloaded bytes could prove when this project captured a response, but only after source rights and storage are authorized. It would not independently establish upstream first-publication time.
- The pages advertise several relevant match-statistic families, but do not provide a Serie A per-fixture completeness report or a verified mapping to every input of the unchanged 19-feature builder.
- The free seven-day sample does not establish that each club has the last 10 overall matches and last 5 venue-specific matches needed for the frozen rolling features.
- The daily build timestamp alone is not a source-before-quote receipt for a particular quote. A future permitted capture would need a private raw-response receipt, local UTC receive time, exact response SHA-256, canonical fixture identity, and a strict `source_received_at_utc < quote_created_at_utc < kickoff_utc` check.

## Decision

**HOLD — do not integrate, download, archive, or run original V2 inference from this candidate yet.**

Reconsider only after:
1. authoritative confirmation of upstream rights for the relevant football statistics and the project's private research use;
2. clarification of the free-sample licence and whether permitted use includes automated private capture;
3. documented exact fields and null/zero semantics for goals, corners, yellow cards and red cards;
4. a metadata-only, no-outcome audit of Serie A per-fixture completeness for the 19 frozen inputs and the rolling windows;
5. an owner-authorized capture path with private raw-byte storage, SHA-256 receipt and pre-quote UTC timestamp;
6. regression parity against the unchanged frozen V2 feature builder.

No API, free-sample or full-archive download is authorized by this audit. No paid plan or API was used.

## Frozen-model and safety invariants

- Model: original `MARKET_ANCHOR_1X2_V2` only.
- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 ordered features; 20×2 weights.
- `active_lambda=0`; `shadow_residual_lambda=1`.
- Historical stability gate remains FAILED; automatic promotion remains false.
- No candidate, weights, feature order, scaler/imputer, production `.pkl`, Supabase, schedule, other-agent settings, main branch or outcome gate changes.
- No provider requests, downloads, training/refit, inference, threshold tuning, protected outcome reads or bets.

## Official documentation reviewed

- Dataset/pricing: https://www.sportsdatavault.com/en/data/ (page states updated 2026-12-21)
- Terms and data licence: https://www.sportsdatavault.com/en/terms (page states updated 2026-12-21)

The review used documentation only. No free-sample link was opened and no data file was downloaded.
