# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-09

This is an offline-only evidence refresh after both official Football-Data policy pages changed their displayed header date from 2026-12-04 to 2026-12-08. It does not grant or infer permission.

## Evidence checked

- Data page: https://football-data.co.uk/data — header displays `Updated: 08/12/26` (2026-12-08), reviewed 2026-12-09T08:53:00Z; local paraphrase note `research/source_rights/evidence/football_data_data_page_20261209.md`.
- Fair-use/contact page: https://football-data.co.uk/contact.php — header displays `Updated: 08/12/26` (2026-12-08), reviewed 2026-12-09T08:53:00Z; local paraphrase note `research/source_rights/evidence/football_data_contact_fair_use_20261209.md`.
- The notes are local paraphrases, not provider page bytes, a provider-issued licence, or proof of the upstream publication time of individual match fields.
- SHA-256 values are stored in `research/source_rights/football_data_co_uk.json` and verified offline by `market_anchor_v2_provider_policy_evidence.py`.
- Data-page note SHA-256: `e8e9cf45f8c18161be5697533f1712cfee925c1efe8e5834273175bdf4fbb7d6`.
- Fair-use note SHA-256: `442881a16b2211405c08445df48526afefebc9c271d760d053078b1f281c614d`.
- Updated rights-manifest Git blob SHA-1: `f3f0bf8523889b03c32b7074a8e1c4c1cbf9ed11`.

## Findings relevant to original V2

The data page continues to limit the free datasets to private individuals and excludes commercial or data-training products using automated bots, scrapers or AI. The contact/fair-use page continues to limit intended use to personal betting or academic research, with manual access or at most light automated downloading twice per week; it excludes commercial and AI data-training projects involving bots/scrapers and says no permission should be assumed when a permission request receives no response.

The data page lists upstream sources by broad category, but does not map each Serie A fixture or each of the original 19 feature fields to an upstream source. It also does not provide per-field first-observed or correction timestamps. Therefore this refresh does not establish a complete source-before-quote provenance chain for each feature.

## Enforcement

The manifest continues to deny automated source capture, frozen inference, AI model training, commercial use, and public-product use. `authorization` remains null. The twice-weekly download ceiling is not treated as authorization. No source download, API request, provider contact, quote read, target-outcome read, feature calculation, inference, training, or Supabase operation occurred.

## Frozen invariants

The original candidate SHA-256, ordered 19-feature contract, 20×2 weights, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate, and 30-event prospective outcome gate are unchanged. This is an evidence/rights refresh only; it does not clear the provider hold.
