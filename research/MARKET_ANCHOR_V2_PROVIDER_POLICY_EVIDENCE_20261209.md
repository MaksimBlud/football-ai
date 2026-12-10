# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-10

This is an offline-only evidence refresh after both official Football-Data policy pages changed their displayed header date from 2026-12-08 to 2026-12-09. It does not grant or infer permission.

## Evidence checked

- Data page: https://football-data.co.uk/data — header displays `Updated: 09/12/26` (2026-12-09), reviewed 2026-12-10T01:05:30Z; local paraphrase note `research/source_rights/evidence/football_data_data_page_20261209.md`.
- Fair-use/contact page: https://football-data.co.uk/contact.php — header displays `Updated: 09/12/26` (2026-12-09), reviewed 2026-12-10T01:05:30Z; local paraphrase note `research/source_rights/evidence/football_data_contact_fair_use_20261209.md`.
- The notes are local paraphrases, not provider page bytes, a provider-issued licence, or proof of the upstream publication time of individual match fields.
- SHA-256 values are stored in `research/source_rights/football_data_co_uk.json` and verified offline by `market_anchor_v2_provider_policy_evidence.py`.
- Data-page note SHA-256: `33ff784d563313ddc2997facd6a2a4b1d23b02560deb1bead34f7921060672c9`.
- Fair-use note SHA-256: `d7cf6066b96c0618893f98e09b2becc54a1520757a75d07d66f40dc0f523475f`.
- Updated rights-manifest Git blob SHA-1: `ab6ced3c3410dbf279725c41c51138134acf3b23`.

## Findings relevant to original V2

The data page continues to limit the free datasets to private individuals and excludes commercial or data-training products using automated bots, scrapers or AI. The contact/fair-use page continues to limit intended use to personal betting or academic research, with manual access or at most light automated downloading twice per week; it excludes commercial and AI data-training projects involving bots/scrapers and says no permission should be assumed when a permission request receives no response.

The data page lists upstream sources by broad category, but does not map each Serie A fixture or each of the original 19 feature fields to an upstream source. It also does not provide per-field first-observed or correction timestamps. Therefore this refresh does not establish a complete source-before-quote provenance chain for each feature.

## Operational implication

The current public `main` still has scheduled V2 source/forward live steps and job-level Supabase credentials. Root default-deny PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; its eight exact-head workflows pass, but it has not been merged. Do not repeat automated Football-Data capture or inference while provider rights and private artifact storage remain unresolved. Existing public artifacts are quarantined; no artifact bytes were opened during this review.

## Enforcement

The manifest continues to deny automated source capture, frozen inference, AI model training, commercial use, and public-product use. `authorization` remains null. The twice-weekly download ceiling is not treated as authorization. No source download, API request, provider contact, quote read, target-outcome read, feature calculation, inference, training, or Supabase operation occurred.

## Frozen invariants

The original candidate SHA-256, ordered 19-feature contract, 20×2 weights, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate, and 30-event prospective outcome gate are unchanged. This is an evidence/rights refresh only; it does not clear the provider hold.
