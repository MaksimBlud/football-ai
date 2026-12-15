# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-14

This is an offline-only evidence refresh after both official Football-Data policy pages displayed the header date `Updated: 14/12/26` (2026-12-14). The pages were reviewed at 2026-12-15T05:47:51Z. This update records published policy wording only; it does not grant or infer permission.

## Evidence checked

- Data page: https://football-data.co.uk/data — header displays `Updated: 14/12/26`; local paraphrase note `research/source_rights/evidence/football_data_data_page_20261214.md`.
- Fair-use/contact page: https://football-data.co.uk/contact.php — header displays `Updated: 14/12/26`; local paraphrase note `research/source_rights/evidence/football_data_contact_fair_use_20261214.md`.
- Both notes are local paraphrases, not provider page bytes, a provider-issued licence, or proof of the upstream publication time of individual match fields.
- Data-page note SHA-256: `a446a9dfc13c661eb558dfd1882a0b7cd0584545bfe1f220083da1af6afbbec4`.
- Fair-use note SHA-256: `83f3e30b2a553df60c99051e6937e1955279dc6df02945500ae60779b5fcf653`.
- Updated rights-manifest Git blob SHA-1: `65be51353eac45a505cc64ef25693fa7b3782c53`.

## Findings relevant to original V2

The data page describes free results, match statistics and odds as intended for private individuals only and excludes commercial or data-training products using automated bots, scrapers or AI. The contact/fair-use page limits intended use to personal betting or academic research, via manual access or at most light automated downloading twice per week; it excludes commercial or AI data-training projects involving bots/scrapers and says no data-use permission should be assumed for out-of-scope use when no response is received.

The data page describes compilation sources by broad category, but does not map each Serie A fixture or each of the original 19 feature fields to an upstream source. It also does not provide per-field first-observed or correction timestamps. Therefore this refresh does not establish a complete source-before-quote provenance chain for each feature.

## Operational implication

The provider manifest continues to deny automated source capture, frozen inference, AI model training, commercial use and public-product use. `authorization` remains null. The twice-weekly download ceiling is not authorization. Public-page policy evidence does not authorize an automated collector or resolve the public GitHub artifact confidentiality issue. Keep the root default-deny hold in place until the rights and storage gates are independently cleared.

## Enforcement and frozen invariants

No CSV/source download, API request, provider contact, Supabase operation, quote read, target-outcome read, feature calculation, inference, training, production `.pkl` change, model-weight/feature-contract change, schedule change, main mutation or merge occurred in this refresh.

The original candidate SHA-256, ordered 19-feature contract, 20×2 weights, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate and 30-event prospective outcome gate are unchanged. This is a policy-evidence refresh only; it does not clear the provider hold.
