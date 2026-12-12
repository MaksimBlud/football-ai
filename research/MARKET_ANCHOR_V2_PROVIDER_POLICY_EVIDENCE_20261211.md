# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-11

This is an offline-only evidence refresh after both official Football-Data policy pages changed their displayed header date from 2026-12-09 to 2026-12-11. It does not grant or infer permission.

## Evidence checked

- Data page: https://football-data.co.uk/data — header displays `Updated: 11/12/26` (2026-12-11), reviewed 2026-12-12T02:01:32Z; local paraphrase note `research/source_rights/evidence/football_data_data_page_20261211.md`.
- Fair-use/contact page: https://football-data.co.uk/contact.php — header displays `Updated: 11/12/26` (2026-12-11), reviewed 2026-12-12T02:01:32Z; local paraphrase note `research/source_rights/evidence/football_data_contact_fair_use_20261211.md`.
- The notes are local paraphrases, not provider page bytes, a provider-issued licence, or proof of the upstream publication time of individual match fields.
- Data-page note SHA-256: `3f657415ee01330f89cc327ef549528755f71975d5b3f194f4a8d21b5a354adc`.
- Fair-use note SHA-256: `3a0dd30bb7db698162dd8e93c9582a86ef00eea1696ae9ca1802871e78daf71c`.
- Updated rights-manifest Git blob SHA-1: `a57fc9a2070ca89d8e1532f4f5dfbb0a461ccd19`.

## Findings relevant to original V2

The data page continues to limit the free datasets to private individuals and excludes commercial or data-training products using automated bots, scrapers or AI. The contact/fair-use page continues to limit intended use to personal betting or academic research, with manual access or at most light automated downloading twice per week; it excludes commercial and AI data-training projects involving bots/scrapers and says no permission should be assumed when a permission request receives no response.

The data page lists upstream sources by broad category, but does not map each Serie A fixture or each of the original 19 feature fields to an upstream source. It also does not provide per-field first-observed or correction timestamps. Therefore this refresh does not establish a complete source-before-quote provenance chain for each feature.

## Operational implication

The current public `main` still has scheduled V2 source/forward live steps and job-level Supabase credentials. Root default-deny PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; its eight PR validation workflows and one push workflow pass, but it has not been merged. Do not repeat automated Football-Data capture or inference while provider rights and private artifact storage remain unresolved. The latest main source capture run #48889288572 uploaded artifact #16574184757; this evidence refresh does not access or open that artifact.

## Enforcement

The manifest continues to deny automated source capture, frozen inference, AI model training, commercial use, and public-product use. `authorization` remains null. The twice-weekly download ceiling is not treated as authorization. No source download, API request, provider contact, quote read, target-outcome read, feature calculation, inference, training, or Supabase operation occurred in this refresh.

## Frozen invariants

The original candidate SHA-256, ordered 19-feature contract, 20×2 weights, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate, and 30-event prospective outcome gate are unchanged. This is an evidence/rights refresh only; it does not clear the provider hold.
